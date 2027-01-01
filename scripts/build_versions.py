#!/usr/bin/env python3
"""서비스 버전별 기준 문서를 조회하고 versions/의 목록을 만든다.

조회: python3 scripts/build_versions.py --show v3.0.0 [--feature FEAT-001]
목록: python3 scripts/build_versions.py
새 ID: python3 scripts/build_versions.py --next-ids
각 문서의 링크도 그 문서가 있는 서비스 버전의 문서로 맞춘다. 목록은 레포의 문서로 계산하므로 직접 고치지 않고, 문서를 바꾼 PR에서 다시 만든다.
"""
import argparse
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from versioning import ROOT, Specs, run, service_key  # noqa: E402

os.chdir(ROOT)
PAGES = "versions"


def planning(specs, service):
    """서비스 버전의 PRD·IA. PRD는 같은 MAJOR 버전 안의 것, IA는 가장 최근 것."""
    target = service_key(service)
    docs = [d for d in specs.plans.values() if d["service"] not in specs.canceled and service_key(d["service"]) <= target]
    result = []
    for name in ("PRD.md", "IA.md"):
        mine = sorted((d for d in docs if d["name"] == name), key=lambda d: service_key(d["service"]), reverse=True)
        result += ([d for d in mine if service_key(d["service"])[0] == target[0]] if name == "PRD.md" else []) or mine[:1]
    return result


def documents(specs, service):
    """서비스 버전의 모든 기준 문서. 취소한 버전은 그 버전이 바꾼 문서만."""
    if service in specs.canceled:
        own = [d for docs in specs.contents.values() for d in docs if d["service"] == service]
        return [d for d in specs.plans.values() if d["service"] == service] + sorted(own, key=place)
    return planning(specs, service) + sorted((d for did in specs.contents if (d := specs.resolve(did, service))), key=place)


def place(doc):
    return doc["feature"], ORDER.index(doc["name"]) if doc["name"] in ORDER else len(ORDER), doc["name"]


ORDER = ("spec.md", "screen-description.md", "wireframe.json")
LABEL = {"spec.md": "기능명세", "screen-description.md": "화면 설명", "wireframe.json": "화면 이미지", "quality-rubric.md": "품질 평가 기준"}


def owner(specs, doc):
    return f"{specs.features[doc['feature']]['title']} ({doc['feature']})" if doc["feature"] in specs.features else doc["feature"] or "전체 계획"


def label(specs, doc):
    if not doc["feature"]:
        return f"{doc['service']} {doc['name'][:-3]}"
    if doc["name"] in LABEL:
        return LABEL[doc["name"]]
    if doc["name"].startswith("policies/"):
        m = re.search(r"^# (.+)$", specs.text(doc["path"]), re.M)
        return f"정책: {m.group(1) if m else doc['name']}"
    return "참고 데이터" if doc["path"].endswith("/") else doc["name"]


def url(doc):
    path = f"{doc['base']}/assets/wireframes/" if doc["name"] == "wireframe.json" else doc["path"]
    return f"../{path}"


def show(service, only):
    specs = Specs()
    if not service_key(service):
        sys.exit(f"서비스 버전 형식 오류: {service}")
    if service not in specs.services:
        sys.exit(f"등록되지 않은 서비스 버전: {service} (등록된 버전: {', '.join(specs.services)})")
    if service in specs.canceled:
        print(f"취소된 서비스 버전: {service} ({specs.canceled[service]['reason']}). 아래는 이 버전에서 바꾼 문서")
    for doc in documents(specs, service):
        if not only or doc["feature"] == only:
            print(f"{owner(specs, doc)}\t{doc['id']}\t{doc['version']}\t{doc['path']}")


def page(specs, service):
    from doc_files import other_version_links
    gone = specs.canceled.get(service)
    lines = [f"# {service} 기획 문서", ""]
    if gone:
        lines += [f"> **취소** · {gone['reason']}. 릴리즈하지 않는 버전이며 아래는 이 버전에서 바꾼 문서이며 다른 버전이 이어받지 않음.", ""]
    else:
        lines += [f"{service}을 만들 때 기준이 되는 문서. 바뀌지 않은 문서는 앞 버전의 문서가 그대로 기준이므로 문서 버전이 {service}보다 앞일 수 있음. 굵은 글씨는 {service}에서 바뀐 문서.", ""]
    lines += ["| 기능 | 문서 | 문서 버전 |", "| --- | --- | --- |"]
    rows = documents(specs, service)
    for doc in rows:
        name = f"[{label(specs, doc)}]({url(doc)})"
        lines.append(f"| {owner(specs, doc)} | {f'**{name}**' if doc['service'] == service and not gone else name} | {doc['version']} |")
    if gone:
        return lines
    ended = [(fid, d) for fid in specs.features if (d := specs.deprecation(fid, service))]
    if ended:
        lines += ["", "## 없어진 기능", "", "| 기능 | 폐기한 버전 | 이유 |", "| --- | --- | --- |"]
        for fid, d in ended:
            last = next((x for v in reversed(specs.services) if service_key(v) < service_key(d["service"]) and v not in specs.canceled for did in specs.contents if (x := specs.resolve(did, v)) and x["feature"] == fid and x["name"] == "spec.md"), None)
            name = f"{specs.features[fid]['title']} ({fid})"
            new = d.get("replaced_by")
            to = f" → {specs.features[new]['title']} ({new})" if new else ""
            lines.append(f"| {f'[{name}]({url(last)})' if last else name} | {d['service']} | {d['reason']}{to} |")
    notes = {}
    for doc in rows:
        if doc["feature"] and doc["path"].endswith(".md"):
            for _, target, right in other_version_links(specs, doc["path"], service):
                right = right or specs.counterpart(target, service)
                did = specs.identify(right or target)
                there = did and right and specs.resolve(did, service)
                if there:
                    text = f"[{specs.features[there['feature']]['title']} {label(specs, there)}]({url(there)})"
                else:
                    old = next((d for d in specs.contents.get(did, []) if target.startswith(d["base"])), None)
                    text = f"{specs.features[old['feature']]['title']} {label(specs, old)}: 이 버전에 없음" if old else f"{target}: 이 버전에 없음"
                notes.setdefault((doc["feature"], doc["path"]), (doc, {}))[1][text] = True
    if notes:
        lines += ["", "## 링크 주의", "", f"아래 문서는 다른 서비스 버전과 함께 쓰여 일부 링크가 다른 버전의 문서로 연결됨. {service}은 오른쪽 문서 기준.", "",
                  "| 읽는 문서 | 이 버전의 기준 문서 |", "| --- | --- |"]
        lines += [f"| [{specs.features[d['feature']]['title']} {label(specs, d)}](../{d['path']}) | {', '.join(texts)} |" for d, texts in notes.values()]
    return lines


def pages():
    """versions/에 들어갈 파일 이름과 내용"""
    specs = Specs()
    lines = ["# 서비스 버전별 기획 문서", "", "지금 만들고 있는 서비스 버전을 선택. 아직 개발하지 않는 다음 버전의 기획도 올라와 있을 수 있으므로 가장 높은 버전이 맞는 버전이 아닐 수 있음. 모르면 기획 담당자에게 확인. `scripts/build_versions.py`로 만드는 파일이므로 직접 수정하지 않음.", "",
             "| 서비스 버전 | 비고 |", "| --- | --- |"]
    result = {}
    for service in reversed(specs.services):
        gone = specs.canceled.get(service)
        lines.append(f"| [{service}]({service}.md) | {'취소 · ' + gone['reason'] if gone else ''} |")
        result[f"{service}.md"] = "\n".join(page(specs, service)) + "\n"
    result["README.md"] = "\n".join(lines) + "\n"
    return result


def write_pages():
    made = pages()
    shutil.rmtree(PAGES, ignore_errors=True)
    os.makedirs(PAGES)
    for name, text in made.items():
        with open(f"{PAGES}/{name}", "w", encoding="utf-8") as f:
            f.write(text)


def outdated():
    """versions/가 지금 문서와 다르면 다른 파일 이름"""
    made = pages()
    have = {n: open(f"{PAGES}/{n}", encoding="utf-8").read() for n in os.listdir(PAGES)} if os.path.isdir(PAGES) else {}
    return sorted(n for n in set(made) | set(have) if made.get(n) != have.get(n))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--show", metavar="서비스_버전", help="해당 서비스 버전의 기준 문서 출력")
    parser.add_argument("--feature")
    parser.add_argument("--next-ids", action="store_true", help="새 기능·화면·문서에 쓸 다음 ID 출력")
    args = parser.parse_args()
    if args.next_ids:
        print(" ".join(Specs().next_id(prefix) for prefix in ("FEAT", "SCR", "DOC")))
    elif args.show:
        show(args.show, args.feature)
    else:
        from doc_files import finish
        finish()
        print("versions/의 서비스 버전별 문서 목록을 다시 만들고 문서 링크를 그 버전의 문서로 맞춤")


if __name__ == "__main__":
    run(main)
