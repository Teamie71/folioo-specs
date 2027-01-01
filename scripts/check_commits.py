#!/usr/bin/env python3
"""PR에 포함된 커밋·브랜치·PR 제목이 AGENTS 「커밋」·「브랜치」 기준을 따르는지 읽기 전용으로 검사한다.

사용: python3 scripts/check_commits.py [--base origin/main] [--head HEAD]
      python3 scripts/check_commits.py --merged    병합된 PR이 번호를 겹쳐 쓰거나 다른 버전의 수정을 놓쳤는지 확인 (main)
CI에서는 BASE_SHA·HEAD_SHA·HEAD_REF·PR_TITLE 환경 변수를 사용한다.
오류가 있으면 종료 코드 1. 유형 판단(fix·add 등)이 맞는지는 검사하지 않는다.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from versioning import Specs, document_key, front_matter, plain, run, service_key, service_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TYPES = ("✨ add", "✏️ change", "🩹 fix", "🔍 clarify", "📌 decision", "🔧 chore")
TITLE = re.compile(r"^(" + "|".join(re.escape(t) for t in TYPES) + r")(\([^()]+\))?: \S")
CONTENT_TYPES = ("add", "change", "fix", "clarify")
# 기록·연결 파일: 내용 커밋에 섞이면 안 됨
RECORD = re.compile(r"(^|/)(manifest\.json|elements\.json|wireframe\.json)$|^registry/|^versions/")
PLANNING_MD = re.compile(r"^(features|updates)/.*\.md$")
FRONT_MATTER_KEY = re.compile(r"^[+-](version|source_version|document_id|document_type|feature_id):")
# planning/<대상>-<작업명>: 대상은 기능 ID(FEAT-003), 서비스 버전(v4.0.0), 대문자로 시작하는 문서명(IA·PRD), 생략 가능.
# 작업명은 영문 소문자·숫자·하이픈. chore/<작업명>.
BRANCH = re.compile(r"^(planning/(([A-Z][A-Za-z0-9]*(-\d{3})?|v\d+\.\d+\.\d+)-)?[a-z0-9]+(-[a-z0-9]+)*|chore/[a-z0-9]+(-[a-z0-9]+)*)$")

errors, warnings, notes = [], [], []


def git(*args):
    out = subprocess.run(["git", *args], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"git {' '.join(args)} 실패: {out.stderr.strip()}")
    return out.stdout


def commit_type(title):
    m = TITLE.match(title)
    return m.group(1).split()[1] if m else None


def changed_lines(sha, paths):
    diff = git("show", "--format=", "-U0", sha, "--", *paths) if paths else ""
    return [line for line in diff.splitlines() if re.match(r"^[+-](?![+-])", line)]


def exists(rev, path):
    return bool(git("ls-tree", "--name-only", rev, path).strip())


def doc_version(rev, path):
    text = git("show", f"{rev}:{path}")
    return (front_matter(text) if path.endswith(".md") else json.loads(text)).get("version")


def canceled(version, head):
    """문서 버전의 서비스 버전이 취소 목록에 있는지 확인"""
    if not exists(head, "registry/canceled.json"):
        return False
    return service_of(version) in {v["service_version"] for v in json.loads(git("show", f"{head}:registry/canceled.json"))["versions"]}


def digest(specs, doc):
    """버전 표기·링크 주소를 뺀 문서 내용. 와이어프레임은 화면 이미지."""
    if doc["path"].endswith(".md"):
        return plain(specs.text(doc["path"]))
    place = doc["base"] + "/assets/wireframes/" if doc["name"] == "wireframe.json" else doc["path"]
    return sorted((p[len(place):], b) for p, b in specs.blobs.items() if p.startswith(place))


def title(specs, doc):
    return f"{specs.features[doc['feature']]['title']} {doc['name']}"


def plans(specs):
    """서비스 버전별로 적용되는 PRD·IA"""
    from build_versions import planning
    return {s: {d["id"]: d for d in planning(specs, s)} for s in specs.services if s not in specs.canceled}


def impact(before, after):
    """PR 전후로 서비스 버전마다 기준 문서가 어떻게 달라지는지 비교"""
    rows, canceled_now = {}, set(after.canceled) - set(before.canceled)
    old_plans, new_plans = plans(before), plans(after)
    lost = [x for x in before.services if x not in after.services]
    if lost:
        print(f"없어진 서비스 버전: {', '.join(lost)} (바꾼 문서가 더 이상 없음)")
    for service in sorted({*after.services, *lost}, key=service_key):
        if service in after.canceled:
            continue
        for did in sorted(set(before.contents) | set(after.contents)):
            old, new = before.resolve(did, service), after.resolve(did, service)
            if old and not new:
                ends = [v for v in after.removed.get(did, []) + list(after.deprecated.get(old["feature"], {})) if service_key(v) <= service_key(service)]
                moved_later = [d for d in after.contents.get(did, []) if service_key(d["service"]) > service_key(service)] and old["path"] not in after.files
                if ends or old["service"] in canceled_now or moved_later:
                    rows.setdefault((title(before, old), "없어짐"), []).append(service)
                else:
                    errors.append(f"{old['path']}: {service}의 기준 문서가 삭제 기록 없이 사라짐. 삭제·폐기·취소는 manage_docs.py 사용")
            elif new and not old:
                rows.setdefault((title(after, new), f"추가 ({new['version']})"), []).append(service)
            elif new and old and (digest(before, old) != digest(after, new) or old["version"] != new["version"]):
                what = f"{old['version']} → {new['version']}" if old["version"] != new["version"] else f"{new['version']} 유지"
                same = digest(before, old) == digest(after, new)
                back = document_key(new["version"]) < document_key(old["version"]) if document_key(new["version"]) and document_key(old["version"]) else False
                rows.setdefault((title(after, new), f"{'번호만 변경' if same else '앞 내용으로 돌아감' if back else '내용 변경'} ({what})"), []).append(service)
        for did, new in new_plans.get(service, {}).items():
            old = old_plans.get(service, {}).get(did)
            if old and plain(before.text(old["path"])) != plain(after.text(new["path"])):
                rows.setdefault((f"{new['service']} {new['name']}", f"내용 변경 ({old['version']}{'' if old['version'] == new['version'] else ' → ' + new['version']})"), []).append(service)
    if rows:
        print("서비스 버전별 영향: 바꾸려던 서비스 버전만 있는지 확인")
        for (name, what), services in sorted(rows.items()):
            print(f"  {name}: {what} · {', '.join(services)}")


def edited_docs(before, after, files):
    """files 때문에 내용이 바뀐 문서 (앞뒤에 모두 있는 것)"""
    found = []
    for did, docs in before.contents.items():
        for doc in docs:
            now = next((d for d in after.contents.get(did, []) if d["path"] == doc["path"]), None)
            if now and any(f == doc["path"] or f.startswith(doc["base"] + "/") for f in files) and digest(before, doc) != digest(after, now):
                found.append(now)
    return found


def missed(fork, head, main, files, shas):
    """한 버전의 수정이 따로 있는 다른 버전에 필요한지 사람이 확인할 목록"""
    found = []
    touched = {d["path"] for d in edited_docs(fork, head, files)}
    # 고친 문서를 따로 둔 뒤 버전
    for doc in edited_docs(fork, head, files):
        for other in {d["path"]: d for specs in (head, main) for d in specs.contents.get(doc["id"], []) if service_key(d["service"]) > service_key(doc["service"]) and specs.resolve(doc["id"], d["service"]) == d}.values():
            if other["path"] not in touched:
                found.append((f"{doc['path']}를 고쳤고 {other['service']}에는 이 문서가 따로 있음 ({other['path']}). 같은 수정이 필요한지 확인", other["path"], doc["path"]))
    # 새로 만든 문서보다 뒤 버전에 이미 따로 있는 문서
    for did, docs in head.contents.items():
        for doc in docs:
            if any(d["path"] == doc["path"] for d in fork.contents.get(did, [])) or head.resolve(did, doc["service"]) != doc:
                continue
            basis = fork.resolve(did, doc["service"])
            if basis and digest(fork, basis) == digest(head, doc):
                if basis["version"] == doc["version"]:
                    found.append((f"{doc['path']}는 {basis['path']}와 내용이 같은데 따로 있음. --only·복원으로 남긴 문서가 아니면 삭제 (앞 버전의 수정이 이어지지 않음)", "", ""))
                continue
            for other in {d["path"]: d for specs in (head, main) for d in specs.contents.get(did, []) if service_key(d["service"]) > service_key(doc["service"]) and specs.resolve(did, d["service"]) == d}.values():
                if other["path"] not in touched and (other["path"] in main.files or other["path"] in fork.files):
                    found.append((f"{doc['path']}를 새로 만들었고 {other['service']}에는 이 문서가 따로 있음 ({other['path']}). 같은 수정이 필요한지 확인", other["path"], doc["path"]))
    # 새로 만든 문서의 바탕이 그 뒤 main에서 바뀜
    for did, docs in head.contents.items():
        for doc in docs:
            if doc["path"] in main.files or doc["path"].endswith("/") or any(d["path"] == doc["path"] for d in fork.contents.get(did, [])):
                continue
            made = next((sha for sha in shas if exists(sha, doc["path"])), None)
            source = main.resolve(did, doc["service"])
            if not made or not source:
                continue
            old = git("merge-base", made, main.rev).strip()
            then = Specs(old)
            was = next((d for d in then.contents.get(did, []) if d["path"] == source["path"]), None)
            if not was or digest(then, was) != digest(main, source):
                found.append((f"{doc['path']}를 만든 뒤 바탕이 된 {source['path']}가 main에서 바뀜. 같은 수정이 필요한지 확인", doc["path"], source["path"]))
    return found


def digest_of(specs, path):
    doc = next((d for docs in specs.contents.values() for d in docs if d["path"] == path), None)
    return doc and digest(specs, doc)


def merged(rev):
    """병합한 PR이 main에서 먼저 쓴 번호를 그대로 썼는지 확인"""
    parents = git("rev-list", "--parents", "-n1", rev).split()[1:]
    if len(parents) != 2:
        print("병합 커밋이 아니므로 확인하지 않음")
        return
    main_side, pr_side = parents
    base = git("merge-base", main_side, pr_side).strip()
    if exists(base, "registry/canceled.json"):
        before, ours, theirs = Specs(base), Specs(main_side), Specs(pr_side)
        files = [f for f in git("diff", "--name-only", base, pr_side).split("\n") if f]
        shas = git("rev-list", "--no-merges", "--reverse", f"{main_side}..{pr_side}").split()
        for text, other, source in missed(before, theirs, ours, files, shas):
            # PR이 이미 알고 있던 내용은 PR 검사에서 확인했으므로 제외
            if other and other not in theirs.files or source in ours.files and source in theirs.files and digest_of(ours, source) != digest_of(theirs, source) and other not in ours.files:
                errors.append(text)
    for path in git("diff", "--name-only", base, pr_side).split("\n"):
        if not (PLANNING_MD.match(path) or path.endswith("/wireframe.json")) or not all(exists(r, path) for r in (base, main_side, pr_side)):
            continue
        old, ours, theirs = (doc_version(r, path) for r in (base, main_side, pr_side))
        if old != theirs and ours == theirs:
            errors.append(f"{path}: 두 PR이 모두 {theirs}을 사용함. 새 PR에서 번호를 기획 담당자에게 확인")
    for e in errors:
        print(f"오류: {e}")
    print(f"병합 확인 완료: 오류 {len(errors)}건")
    sys.exit(1 if errors else 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=os.environ.get("BASE_SHA") or "origin/main")
    parser.add_argument("--head", default=os.environ.get("HEAD_SHA") or "HEAD")
    parser.add_argument("--branch", default=os.environ.get("HEAD_REF"))
    parser.add_argument("--pr-title", default=os.environ.get("PR_TITLE"))
    parser.add_argument("--merged", action="store_true")
    args = parser.parse_args()
    if args.merged:
        return merged(args.head)

    branch = args.branch or git("rev-parse", "--abbrev-ref", args.head).strip()
    if branch not in ("HEAD", "main") and not BRANCH.match(branch):
        errors.append(f"브랜치 이름 형식 오류 ({branch}): planning/<대상>-<작업명> 또는 chore/<작업명>")
    if args.pr_title is not None and not TITLE.match(args.pr_title):
        errors.append(f"PR 제목 형식 오류 ({args.pr_title}): `이모지 유형: 한글 변경 요약`")

    # PR 이벤트의 base가 오래됐으면 최신 main을 기준으로 사용
    base = args.base
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, "origin/main"], capture_output=True).returncode == 0:
        base = "origin/main"
    shas = git("rev-list", "--no-merges", "--reverse", f"{base}..{args.head}").split()
    for sha in shas:
        title = git("log", "-1", "--format=%s", sha).strip()
        label = f"{sha[:7]} {title}"
        kind = commit_type(title)
        if not kind:
            errors.append(f"{label}: 제목 형식 오류 (유형: {', '.join(TYPES)})")
            continue
        files = git("show", "--name-only", "--format=", sha).split("\n")
        files = [f for f in files if f]
        if kind == "decision":
            others = [f for f in files if not f.startswith("decisions/")]
            if others:
                errors.append(f"{label}: decision 커밋에 결정 기록 외 파일 포함 ({', '.join(others[:3])})")
        if kind in CONTENT_TYPES:
            # 서비스 버전 취소는 manage_docs.py가 한 번에 바꾸므로 한 커밋으로 작성
            records = [f for f in files if RECORD.search(f)]
            if records and "registry/canceled.json" not in files:
                errors.append(f"{label}: 내용 커밋에 기록 파일 포함, chore 커밋으로 분리 ({', '.join(records[:3])})")
            md = [f for f in files if PLANNING_MD.match(f)]
            if any(FRONT_MATTER_KEY.match(line) for line in changed_lines(sha, md)):
                warnings.append(f"{label}: 내용 커밋에서 front matter 버전·출처 변경. 기록 커밋으로 분리할 대상인지 확인")
        if kind == "chore":
            # 새로 만든 버전 폴더의 문서는 제외
            md = [f for f in files if PLANNING_MD.match(f) and exists(f"{sha}^", f)]
            body = [line for line in changed_lines(sha, md) if not FRONT_MATTER_KEY.match(line)]
            if body:
                warnings.append(f"{label}: chore 커밋이 기획 문서 본문 {len(body)}줄 변경. 기획 내용이 바뀌지 않았는지 확인")

    # PR이 직접 바꾼 파일만 검사 (main을 합치며 들어온 커밋은 위 rev-list에서 제외)
    fork, tip = git("merge-base", base, args.head).strip(), git("rev-parse", base).strip()
    changed = {sha: [f for f in git("show", "--name-only", "--format=", sha).split("\n") if f] for sha in shas}
    content, touched = set(), set()
    for sha, files in changed.items():
        docs = {f for f in files if PLANNING_MD.match(f) or f.endswith("/wireframe.json")}
        # 화면 이미지가 바뀌면 와이어프레임이 바뀐 것으로 봄
        docs |= {f.split("/assets/wireframes/")[0] + "/wireframe.json" for f in files if "/assets/wireframes/" in f}
        touched |= docs
        if commit_type(git("log", "-1", "--format=%s", sha).strip()) in ("add", "change", "fix"):
            content |= docs
    for path in sorted(touched):
        if not exists(args.head, path):
            continue
        new, start = doc_version(args.head, path), fork
        if not exists(start, path) or not document_key(new):
            continue
        old = doc_version(start, path)
        latest = doc_version(tip, path) if exists(tip, path) else old
        if not (document_key(old) and document_key(latest)):
            continue
        if old != new:
            notes.append(f"{path}: {old} → {new}")
        if document_key(new) < document_key(latest) and not canceled(latest, args.head):
            if old != new:
                errors.append(f"{path}: 문서 버전이 main보다 뒤로 감 ({latest} → {new}). 병합한 내용을 되돌릴 때도 번호는 뒤로 가지 않음")
            elif path in content:
                errors.append(f"{path}: main의 문서 버전이 {latest}로 올라감. main을 합친 뒤 번호를 기획 담당자에게 다시 확인")
        elif old != new and new == latest:
            errors.append(f"{path}: 다른 PR이 {latest}을 먼저 사용함. main을 합친 뒤 번호를 기획 담당자에게 다시 확인")
        elif old == new and path in content and (path.endswith(".json") or plain(git("show", f"{start}:{path}")) != plain(git("show", f"{args.head}:{path}"))):
            notes.append(f"{path}: 내용이 바뀌었고 버전은 {new} 유지")
    if exists(fork, "registry/canceled.json") and exists(args.head, "registry/canceled.json"):
        try:
            before, after, main_now = Specs(fork), Specs(args.head), Specs(tip)
            fresh = [s for s in after.services if s not in before.services and s not in after.canceled]
            if fresh:
                print(f"새 서비스 버전: {', '.join(fresh)}. 기획 담당자가 정한 번호인지 확인")
            impact(before, after)
            for doc in edited_docs(before, after, [f for files in changed.values() for f in files]):
                if doc["service"] in before.canceled:
                    warnings.append(f"{doc['path']}: 취소한 서비스 버전의 문서를 고침. 다시 진행하려면 manage_docs.py restore --from 사용")
            for text, _, _ in missed(before, after, main_now, [f for files in changed.values() for f in files], shas):
                print(f"확인 필요: {text}")
        except (ValueError, KeyError) as exc:
            errors.append(f"기준 문서를 읽지 못함 ({exc}). check_specs.py 오류를 먼저 수정")
    if notes:
        print("버전 확인: 아래가 기획 담당자가 정한 버전과 같은지 확인")
        for n in sorted(set(notes)):
            print(f"  {n}")

    for w in warnings:
        print(f"경고: {w}")
    for e in errors:
        print(f"오류: {e}")
    print(f"커밋 {len(shas)}개 검사 완료: 오류 {len(errors)}건, 경고 {len(warnings)}건")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    run(main)
