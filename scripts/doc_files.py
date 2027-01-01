"""문서 파일을 복사·이동하고 링크를 맞추는 공통 함수. open_version.py와 manage_docs.py가 사용한다."""
import contextlib
import json
import os
import re
import shutil
import subprocess
import tempfile

from versioning import PLACE, ROOT, Specs, git, service_key

LINK = re.compile(r"\]\(([^)\s]+)\)")
KEPT = ("features", "updates", "registry", "versions")
OUTSIDE = re.compile(r"^[a-z]+:|^#")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_json(path, data):
    write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def target_of(path, raw):
    """문서의 상대 링크가 가리키는 레포 경로"""
    return os.path.normpath(os.path.join(os.path.dirname(path), raw.partition("#")[0]))


def link_to(target, path, raw):
    """path의 링크 raw를 target으로 바꾼 주소. 끝의 /와 #절은 유지."""
    name, mark, fragment = raw.partition("#")
    return os.path.relpath(target, os.path.dirname(path)) + ("/" if name.endswith("/") else "") + mark + fragment


def manifest_of(base, feature):
    path = f"{base}/manifest.json"
    return read_json(path) if os.path.exists(path) else {"schema_version": 1, "feature_id": feature, "documents": [], "assets": []}


def save_manifest(base, data):
    """수집 정보를 쓰고, 폴더에 남은 내용이 없으면 폴더를 지운다."""
    files = [f for _, _, names in os.walk(base) for f in names if f != "manifest.json"]
    if files or data.get("removed") or data.get("deprecated"):
        write_json(f"{base}/manifest.json", data)
    elif os.path.isdir(base):
        shutil.rmtree(base)
    for d, _, _ in sorted(os.walk("features"), reverse=True):
        if not os.listdir(d):
            os.rmdir(d)


def set_version(doc, version):
    """문서에 기획 담당자가 정한 버전을 적는다."""
    path = doc["path"]
    if path.endswith(".md"):
        write(path, re.sub(r"^version: .*$", f'version: "{version}"', open(path, encoding="utf-8").read(), count=1, flags=re.M))
    elif path.endswith(".json"):
        write_json(path, {**read_json(path), "version": version})
        elements = f"{doc['base']}/elements.json"
        if os.path.exists(elements) and read_json(elements).get("source_version"):
            write_json(elements, {**read_json(elements), "source_version": version})
    else:
        data = read_json(f"{doc['base']}/manifest.json")
        next(d for d in data["documents"] if d["document_id"] == doc["id"])["version"] = version
        write_json(f"{doc['base']}/manifest.json", data)


def owns(doc, asset):
    """수집 정보의 이미지가 이 문서의 것인지"""
    screen = asset["path"].startswith("assets/wireframes/")
    return screen if doc["name"] == "wireframe.json" else not screen and doc["name"].endswith(".md")


def copy_doc(specs, doc, base, feature=None, rev=None):
    """문서와 딸린 파일, 수집 정보를 다른 버전 폴더(base)로 복사한다. 링크 대상은 그대로다. rev면 그 커밋의 내용을 쓴다."""
    for name in specs.parts(doc):
        dest = base + name[len(doc["base"]):]
        data = subprocess.run(["git", "show", f"{rev}:{name}"], capture_output=True, check=True, cwd=ROOT).stdout if rev else open(name, "rb").read()
        if name.endswith(".md"):
            # 수집 정보(manifest.json)는 새 폴더의 것을 가리킴
            place = lambda raw: f"{base}/manifest.json" if target_of(name, raw) == f"{doc['base']}/manifest.json" else target_of(name, raw)  # noqa: E731
            text = LINK.sub(lambda m: m.group(0) if OUTSIDE.match(m.group(1)) else f"]({link_to(place(m.group(1)), dest, m.group(1))})", data.decode())
            if feature:
                text = re.sub(r"^feature_id: .*$", f"feature_id: {feature}", text, count=1, flags=re.M)
            data = text.encode()
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
    source = specs.json(f"{doc['base']}/manifest.json")
    made = manifest_of(base, feature or doc["feature"])
    made["documents"] = [d for d in made["documents"] if d["document_id"] != doc["id"]] + [d for d in source["documents"] if d["document_id"] == doc["id"]]
    used = {n[len(doc["base"]) + 1:] for n in specs.parts(doc)}
    made["assets"] = [a for a in made["assets"] if a["path"] not in used] + [a for a in source["assets"] if a["path"] in used]
    if doc["name"] == "spec.md":
        made["planning_refs"] = source.get("planning_refs", [])
    made["removed"] = [d for d in made.get("removed", []) if d != doc["id"]]
    if not made["removed"]:
        del made["removed"]
    write_json(f"{base}/manifest.json", made)
    return {**doc, "base": base, "path": f"{base}/{doc['name']}", "service": base.split("/")[2], "feature": feature or doc["feature"]}


def delete_doc(specs, doc):
    """문서와 딸린 파일, 수집 정보를 지운다."""
    used = {n[len(doc["base"]) + 1:] for n in specs.parts(doc)}
    for name in used:
        if os.path.exists(f"{doc['base']}/{name}"):
            os.remove(f"{doc['base']}/{name}")
    data = manifest_of(doc["base"], doc["feature"])
    data["documents"] = [d for d in data["documents"] if d["document_id"] != doc["id"]]
    data["assets"] = [a for a in data["assets"] if a["path"] not in used]
    if doc["name"] == "spec.md":
        data.pop("planning_refs", None)
    save_manifest(doc["base"], data)


def published():
    """main에 반영된 마지막 커밋 (main을 찾지 못하면 현재 커밋)"""
    try:
        return git("merge-base", "HEAD", "origin/main").strip()
    except RuntimeError:
        return git("rev-parse", "HEAD").strip()


def is_new(doc, rev):
    """아직 main에 없는 문서인지"""
    return not git("ls-tree", "--name-only", rev, doc["path"].rstrip("/")).strip()


def unpublished(specs, doc, rev):
    """작업 중에 고치거나 새로 만들어 아직 main에 없는 파일"""
    if is_new(doc, rev):
        return [doc["path"]]
    names = set(specs.parts(doc))
    changed = git("diff", "--name-only", rev, "--", *sorted(names)).split("\n")
    fresh = [n for n in names if not git("ls-tree", "--name-only", rev, n).strip()]
    return sorted({c for c in changed if c} | set(fresh))


def mark(path, word, reason):
    """제목 아래에 취소·폐기·삭제 안내를 넣는다."""
    write(path, re.sub(r"^(# .+\n\n?)", lambda m: f"{m.group(1)}> **{word}** · {reason}\n\n", open(path, encoding="utf-8").read(), count=1, flags=re.M))


def unmark(path):
    write(path, re.sub(r"^> \*\*(?:취소|폐기|삭제)\*\* · .*\n\n", "", open(path, encoding="utf-8").read(), flags=re.M))


def deliberate(line):
    """다른 버전을 일부러 가리키는 줄"""
    return line.startswith("> ") or "이전 기획" in line or "이후 기획" in line


def other_version_links(specs, path, service):
    """문서의 링크 중 이 서비스 버전의 기준 문서가 아닌 곳으로 가는 것 (링크, 지금 대상, 기준 문서 또는 None)"""
    found = []
    for line in specs.text(path).split("\n"):
        if deliberate(line):
            continue
        raws = LINK.findall(line)
        for raw in raws:
            target = None if OUTSIDE.match(raw) else target_of(path, raw)
            if not target or not PLACE.fullmatch(target) or target.endswith("/manifest.json") or not specs.identify(target):
                continue
            right = specs.relocate(target, service)
            other = None if right else specs.counterpart(target, service)
            if other and specs.identify(other) in {specs.identify(target_of(path, r)) for r in raws if not OUTSIDE.match(r)}:
                continue  # 같은 줄에서 통합 전후 기능을 함께 안내하는 링크
            right = right and right.rstrip("/")
            if right != target:
                found.append((raw, target, right))
    return found


def relink():
    """각 문서의 링크를 그 문서가 있는 서비스 버전의 기준 문서로 맞춘다."""
    specs, changed = Specs(), []
    for path in [p for p in specs.files if p.startswith(("features/", "updates/")) and p.endswith(".md")]:
        service = path.split("/")[1 if path.startswith("updates/") else 2]
        if service in specs.canceled:
            continue
        right = {raw: new for raw, _, new in other_version_links(specs, path, service) if new and os.path.exists(new)}
        if right:
            text = "\n".join(line if deliberate(line) else LINK.sub(lambda m: f"]({link_to(right[m.group(1)], path, m.group(1))})" if m.group(1) in right else m.group(0), line) for line in specs.text(path).split("\n"))
            write(path, text)
            changed.append(path)
        retarget(specs, path, service)
    return changed


def retarget(specs, path, service):
    """「이전 기획」 링크의 대상이 취소 등으로 없어졌으면 남아 있는 바로 앞 버전의 문서로 연결한다."""
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        if not deliberate(line):
            continue

        def link(m):
            target = None if OUTSIDE.match(m.group(2)) else target_of(path, m.group(2))
            place = target and PLACE.fullmatch(target)
            did = place and not os.path.exists(target) and specs.identify(target)
            past = [d for d in specs.contents.get(did, []) if service_key(d["service"]) < service_key(service) and d["service"] not in specs.canceled] if did else []
            return f"[{m.group(1).replace(place.group(3), past[-1]['service'])}]({link_to(past[-1]['path'], path, m.group(2))})" if past else m.group(0)
        lines[i] = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", link, line)
    text = "\n".join(lines)
    if text != open(path, encoding="utf-8").read():
        write(path, text)


def broken_links():
    """대상 파일이 없는 상대 링크 (문서, 대상)"""
    found = set()
    for top in ("features", "updates"):
        for d, _, names in os.walk(top):
            for name in [n for n in names if n.endswith(".md")]:
                path = f"{d}/{name}"
                for raw in LINK.findall(open(path, encoding="utf-8").read()):
                    if not OUTSIDE.match(raw) and not os.path.exists(target_of(path, raw)):
                        found.add((path, target_of(path, raw)))
    return found


def finish():
    """파일을 바꾼 뒤 링크와 버전별 문서 목록을 맞춘다."""
    from build_versions import write_pages
    relink()
    write_pages()


@contextlib.contextmanager
def all_or_nothing():
    """중간에 실패하면 파일을 실행 전 상태로 되돌린다."""
    with tempfile.TemporaryDirectory() as temp:
        for top in KEPT:
            if os.path.isdir(top):
                shutil.copytree(top, f"{temp}/{top}")
        try:
            yield
        except BaseException as exc:
            if not (isinstance(exc, SystemExit) and not exc.code):
                for top in KEPT:
                    shutil.rmtree(top, ignore_errors=True)
                    if os.path.isdir(f"{temp}/{top}"):
                        shutil.copytree(f"{temp}/{top}", top)
            raise


os.chdir(ROOT)
