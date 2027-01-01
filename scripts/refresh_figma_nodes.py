#!/usr/bin/env python3
"""Figma 페이지를 복제한 뒤 바뀐 노드 ID와 화면설계서 버전을 한 기능의 문서에 반영한다.

페이지를 복제하면 노드 ID의 앞 번호만 바뀌는 성질을 이용한다(2217:4134 → 2318:4134).
사용: python3 scripts/refresh_figma_nodes.py FEAT-001 --from 2217 --to 2318 --page "v3.0.1-1 (27.01.05)" [--write]
--write가 없으면 바뀔 내용만 출력한다. 새로 그린 화면·요소는 앞 번호 규칙을 따르지 않으므로 Figma에서 대조해 직접 고친다.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from versioning import document_key, page_version, service_of  # noqa: E402

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
parser = argparse.ArgumentParser()
parser.add_argument("feature")
parser.add_argument("--from", dest="old", required=True)
parser.add_argument("--to", dest="new", required=True)
parser.add_argument("--file-key", help="화면설계서를 새 Figma 파일로 옮겼을 때 새 파일 키")
parser.add_argument("--file-name", help="새 Figma 파일 이름")
parser.add_argument("--page", required=True, help="새 Figma 페이지 이름")
parser.add_argument("--write", action="store_true")
args = parser.parse_args()
if not (args.old.isdigit() and args.new.isdigit()):
    parser.error("--from·--to는 노드 ID의 앞 번호(숫자)")
version = page_version(args.page)
if not version:
    parser.error("페이지 이름은 v<서비스 버전>-<수정 차수>로 시작")
service = service_of(version)
bases = [b for b in glob.glob(f"features/{args.feature}-*/{service}") if os.path.exists(f"{b}/wireframe.json")]
if len(bases) != 1:
    parser.error(f"{args.feature}의 {service} 폴더에 화면 문서가 없음. 먼저 open_version.py {service} {args.feature} screen-description.md --version {version} 실행")
base = bases[0]
counts = {"교체": 0, "미교체": set()}
KEEP = ("previous_", "image_region")


def swap(value, key=""):
    if isinstance(value, dict):
        return {k: v if k.startswith(KEEP) else swap(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [swap(v, key) for v in value]
    if isinstance(value, str) and ("node_id" in key or key in ("url", "source_url")):
        out, n = re.subn(rf"(^|node-id=){args.old}([:-])(?=\d)", rf"\g<1>{args.new}\2", value)
        counts["교체"] += n
        if args.file_key:
            out = out.replace(f"/design/{old_key}/", f"/design/{args.file_key}/")
        if not n and re.search(r"^\d+:\d+$|node-id=\d+", value):
            counts["미교체"].add(value)
        return out
    return value


writes = {}


def load(path):
    return json.load(open(path, encoding="utf-8"))


def save(path, text):
    writes[path] = text


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


wf = load(f"{base}/wireframe.json")
before = wf["version"]
if document_key(version) < document_key(before):
    parser.error(f"{version}이 현재 버전 {before}보다 앞 번호")
pages = [wf["figma"]["page"]] if "page" in wf["figma"] else wf["figma"]["pages"]
mine = [p for p in pages if p["node_id"].startswith(f"{args.old}:")]
if len(mine) != 1:
    parser.error(f"앞 번호가 {args.old}인 Figma 페이지가 연결되어 있지 않음 (연결된 페이지: {', '.join(p['node_id'] for p in pages)})")
if len(pages) > 1 and version != before and document_key(version) < max(document_key(page_version(p["name"])) for p in pages if p not in mine and page_version(p["name"])):
    parser.error("다른 연결 페이지보다 앞 번호")
if args.file_key and not args.file_name:
    parser.error("--file-key를 쓰면 --file-name도 필요")
old_key = wf["figma"]["file_key"]
wf = swap(wf)
if args.file_key:
    wf["figma"].update(file_key=args.file_key, file_name=args.file_name)
wf["version"] = version
for page in [wf["figma"]["page"]] if "page" in wf["figma"] else wf["figma"]["pages"]:
    if page["node_id"].startswith(f"{args.new}:"):
        page["name"] = args.page
save(f"{base}/wireframe.json", dump(wf))

mf = load(f"{base}/manifest.json")
for doc in mf["documents"]:
    if doc["type"] in ("screen-description", "wireframe"):
        old_url = doc.get("source_url")
        doc.update(swap(doc))
        if doc.get("source_url") != old_url:
            doc["previous_source_url"] = old_url
        doc["source_page_name"] = args.page
        if args.file_key and "source_file_key" in doc:
            doc["source_file_key"] = args.file_key
save(f"{base}/manifest.json", dump(mf))

el = load(f"{base}/elements.json")
if el.get("source_version"):
    el["source_version"] = version
save(f"{base}/elements.json", dump(el))

path = f"{base}/screen-description.md"
text = open(path, encoding="utf-8").read()
text, n = re.subn(rf"node-id={args.old}-(?=\d)", f"node-id={args.new}-", text)
counts["교체"] += n
if args.file_key:
    text = text.replace(f"/design/{old_key}/", f"/design/{args.file_key}/")
text = re.sub(r'^version: .*$', f'version: "{version}"', text, count=1, flags=re.M)
save(path, text)
if not counts["교체"]:
    sys.exit(f"오류: 앞 번호가 {args.old}인 노드 ID가 없음. 파일을 바꾸지 않음")
if args.write:
    for name, body in writes.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write(body)

print(f"{args.feature}: {before} → {version}, 노드 ID {counts['교체']}곳 교체{'' if args.write else ' 예정 (--write로 적용)'}")
for value in sorted(counts["미교체"]):
    print(f"확인 필요: {value} (앞 번호가 {args.old}가 아님)")
print("이어서 할 일: Figma에서 화면·설명 노드 대조, 본문의 페이지 이름·수집 시각·원문 해시 갱신, 바뀐 화면 이미지 교체")
