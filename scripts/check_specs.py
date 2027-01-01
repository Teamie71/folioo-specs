#!/usr/bin/env python3
"""Folioo 기획 레포의 AGENTS 기준 정합성을 읽기 전용으로 검사한다.

사용: python3 scripts/check_specs.py
오류가 있으면 종료 코드 1. 파일을 수정하지 않는다.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import versioning  # noqa: E402
from versioning import LEGACY, PLACE, Specs, document_key, page_version, service_key, service_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        err(f"{path}: JSON 형식 오류 ({exc})")
        return None


def front_matter(path):
    return versioning.front_matter(open(path, encoding="utf-8").read())


def feature_glob(pattern):
    """모든 기능의 버전 폴더에서 파일을 찾는다."""
    return sorted(p for p in glob.glob(f"features/*/*/{pattern}") if not p.endswith("/deprecated.md"))


FOLDER = re.compile(r"(FEAT-\d{3})-[a-z0-9]+(?:-[a-z0-9]+){0,2}")


# 1. JSON 형식
for path in sorted(glob.glob("**/*.json", recursive=True)):
    load_json(path)

for path in sorted(glob.glob("**/*.md", recursive=True)):
    if re.search(r"^(<{7}|>{7}) ", open(path, encoding="utf-8").read(), re.M):
        err(f"{path}: 병합 충돌 표시가 남아 있음")
if errors:
    # 읽을 수 없는 파일이 있으면 나머지 검사는 의미가 없으므로 그것만 알림
    for e in errors:
        print(f"오류: {e}")
    print(f"검사 중단: 읽을 수 없는 파일 {len(errors)}건. 충돌을 해결한 뒤 다시 실행 (versions/는 build_versions.py로 다시 만들고, manifest.json·features.json은 양쪽 항목을 모두 남김)")
    sys.exit(1)

# 옛 버전 표기
for root in ("features", "updates", "decisions", "registry"):
    for path in sorted(glob.glob(f"{root}/**/*.md", recursive=True) + glob.glob(f"{root}/**/*.json", recursive=True)):
        old = sorted({m.group(0) for m in LEGACY.finditer(open(path, encoding="utf-8").read())})
        if old:
            warn(f"{path}: 버전 규칙과 다른 표기 {', '.join(f'{v} → {versioning.new_notation(v)}' for v in old)} 변경 제안 (기획 담당자가 승인하면 변경)")

# 2. 상대 링크
md_files = sorted(p for p in set(glob.glob("**/*.md", recursive=True)) if not p.startswith("versions/"))
for md in md_files:
    text = open(md, encoding="utf-8").read()
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^[a-z]+:", link) or link.startswith("#"):
            continue
        target = os.path.normpath(os.path.join(os.path.dirname(md), link.split("#")[0]))
        if not os.path.exists(target):
            err(f"{md}: 상대 링크 대상 없음 ({link})")

# 3. 기능 색인
for name in ("documents", "screens", "versions", "updates"):
    if os.path.exists(f"registry/{name}.json"):
        err(f"registry/{name}.json: 쓰지 않는 색인 (문서·화면은 각 문서에서 읽음)")
IDS = [i.get("feature_id") for i in (load_json("registry/features.json") or {}).get("features", [])]
for ident in {i for i in IDS if IDS.count(i) > 1}:
    err(f"registry/features.json: 중복 ID {ident}")
for item in (load_json("registry/features.json") or {}).get("features", []):
    for key in set(item) - {"feature_id", "title", "path"}:
        err(f"registry/features.json: {item.get('feature_id')}에 {key} 기록 (버전마다 다른 내용은 버전 폴더에서 관리)")

# 4. 서비스 버전 폴더
for folder in sorted(glob.glob("updates/*/")):
    name = os.path.basename(folder.rstrip("/"))
    if not service_key(name):
        err(f"{folder}: 폴더명이 서비스 버전 형식(v0.0.0)이 아님")
        continue
    if service_key(name)[2]:
        err(f"{folder}: PATCH 버전은 업데이트 폴더를 만들지 않음")
    data = load_json(f"{folder}manifest.json") or {}
    if data.get("service_version") != name:
        err(f"{folder}manifest.json: service_version {data.get('service_version')}가 폴더와 다름")
    for key in ("features", "update_id"):
        if key in data:
            err(f"{folder}manifest.json: 삭제된 {key} 기록 (서비스 버전별 문서는 versions/에서 확인)")
# 5. 기능 manifest·문서 버전·이미지 기록
for path in sorted(feature_glob("manifest.json")):
    data = load_json(path) or {}
    base = os.path.dirname(path)
    place = PLACE.fullmatch(path)
    if not place:
        continue
    if data.get("feature_id") != place.group(2):
        err(f"{path}: feature_id {data.get('feature_id')}가 폴더와 다름")
    listed = {os.path.normpath(d.get("path", "")) for d in data.get("documents", [])}
    for found in sorted(glob.glob(f"{base}/*.md") + glob.glob(f"{base}/policies/*.md") + glob.glob(f"{base}/wireframe.json")):
        if os.path.relpath(found, base) not in listed:
            err(f"{path}: documents[]에 없는 문서 ({os.path.relpath(found, base)})")
    if "version_policy" in data:
        err(f"{path}: 삭제된 version_policy 기록")
    for key in ("last_changed_update_id", "title"):
        if key in data:
            err(f"{path}: 삭제된 {key} 기록")
    for doc in data.get("documents", []):
        doc_path = os.path.join(base, doc.get("path", ""))
        did = doc.get("document_id")
        if not os.path.exists(doc_path):
            err(f"{path}: {did} 문서 경로 없음 ({doc.get('path')})")
            continue
        if "repository_content_sha256" in doc:
            err(f"{path}: {did}에 삭제된 레포 파일 해시 기록")
        if "version_policy" in doc:
            err(f"{path}: {did}에 삭제된 version_policy 기록")
        if doc.get("type") == "reference-data":
            if not document_key(doc.get("version")):
                err(f"{path}: {did} 참고 데이터 버전 형식 오류 ({doc.get('version')})")
        elif "version" in doc:
            err(f"{path}: {did} 버전 중복 기록 (문서 front matter 또는 wireframe.json에만 기록)")
    sd_path, wf_path = os.path.join(base, "screen-description.md"), os.path.join(base, "wireframe.json")
    if os.path.exists(sd_path) and os.path.exists(wf_path):
        sd_fm = front_matter(sd_path)
        wf_data = load_json(wf_path) or {}
        if "version_policy" in wf_data:
            err(f"{wf_path}: 삭제된 version_policy 기록")
        wf_version = wf_data.get("version")
        if sd_fm.get("version") != wf_version:
            err(f"{sd_path}: version {sd_fm.get('version')}와 wireframe.json version {wf_version} 불일치 (같은 화면설계서 버전 사용)")
        figma = wf_data.get("figma") or {}
        pages = [figma["page"]] if figma.get("page") else figma.get("pages", [])
        page_versions = [v for v in (page_version(p.get("name", "")) for p in pages) if v]
        latest_page = max(page_versions, key=document_key) if page_versions else None
        if latest_page and latest_page != wf_version:
            err(f"{wf_path}: version {wf_version}와 연결한 최신 Figma 페이지 버전 {latest_page} 불일치")
        if "revisions" in wf_data:
            err(f"{wf_path}: revisions[] 대신 previous_versions[] 사용")
        prev_keys = []
        for prev in wf_data.get("previous_versions", []):
            pv = prev.get("version")
            if not document_key(pv):
                err(f"{wf_path}: previous_versions 버전 형식 오류 ({pv})")
                continue
            if document_key(wf_version) and document_key(pv) >= document_key(wf_version):
                err(f"{wf_path}: previous_versions {pv}가 현재 버전 {wf_version}보다 이전이 아님")
            prev_keys.append(document_key(pv))
        if prev_keys != sorted(prev_keys, reverse=True):
            err(f"{wf_path}: previous_versions[]는 최신 순으로 기록")
        screen_sets = [wf_data.get("screens", [])] + [prev.get("screens", []) for prev in wf_data.get("previous_versions", [])]
        for screens in screen_sets:
            for screen in screens:
                paths = [screen.get("image_path")] + [a.get("image_path") for a in screen.get("auxiliary_nodes", [])]
                for img in filter(None, paths):
                    if not os.path.exists(os.path.join(base, img)):
                        err(f"{wf_path}: 이미지 경로 없음 ({img})")
        if wf_data.get("section_image_path") and not os.path.exists(os.path.join(base, wf_data["section_image_path"])):
            err(f"{wf_path}: Section 이미지 경로 없음 ({wf_data['section_image_path']})")
        el_path = os.path.join(base, "elements.json")
        if os.path.exists(el_path):
            el_version = (load_json(el_path) or {}).get("source_version")
            if el_version and el_version != wf_version:
                err(f"{el_path}: source_version {el_version}와 wireframe.json version {wf_version} 불일치")
        for key in ("source_version", "wireframe_version"):
            if key in sd_fm:
                err(f"{sd_path}: 화면설계서 버전을 {key}로 반복 기록 (version 하나만 사용)")
            if key in wf_data:
                err(f"{wf_path}: 화면설계서 버전을 {key}로 반복 기록 (version 하나만 사용)")
    recorded = set()
    for asset in data.get("assets", []):
        recorded.add(asset.get("path"))
        if "sha256" in asset:
            err(f"{path}: assets[]에 삭제된 레포 파일 해시 기록 ({asset.get('path')})")
        if not os.path.exists(os.path.join(base, asset.get("path", ""))):
            err(f"{path}: 기록된 이미지 없음 ({asset.get('path')})")
    for image in glob.glob(os.path.join(base, "assets", "wireframes", "**", "*.png"), recursive=True):
        rel = os.path.relpath(image, base)
        if rel not in recorded:
            err(f"{path}: assets[]에 없는 이미지 ({rel})")

# 6. 문서 front matter 버전·도입 표기
for md in sorted(feature_glob("*.md") + feature_glob("policies/*.md") + glob.glob("updates/*/*.md")):
    fm = front_matter(md)
    for key in ("version_policy", "update_id"):
        if key in fm:
            err(f"{md}: front matter에 삭제된 {key} 기록")
    if not document_key(fm.get("version")):
        err(f"{md}: 문서 버전 형식 오류 ({fm.get('version')}, v<서비스 버전>-<수정 차수>)")
    elif md.startswith("updates/") and service_of(fm["version"]) != md.split("/")[1]:
        err(f"{md}: 문서 버전 {fm['version']}이 폴더의 서비스 버전과 다름")
    kind = fm.get("document_type")
    if kind in ("feature-spec", "feature-policy") or md.endswith("/spec.md"):
        if not re.search(r"^- 도입: v\d+\.\d+\.\d+", open(md, encoding="utf-8").read(), re.M):
            err(f"{md}: 상단 「도입: v0.0.0」 표기 없음")

# 7. 화면 설명 ↔ elements.json·이전 버전 이미지
try:
    SPECS = Specs()
except (ValueError, KeyError, TypeError, AttributeError) as exc:
    SPECS = None
    err(f"문서를 읽지 못함 ({exc})")
ELEMENTS = {}


def elements_at(path):
    """문서가 있는 서비스 버전의 모든 화면요소"""
    service = PLACE.fullmatch(path).group(3) if PLACE.fullmatch(path) else None
    if service not in ELEMENTS:
        ELEMENTS[service] = {}
        docs = [d for did in SPECS.contents for d in (SPECS.contents[did] if not service else [SPECS.resolve(did, service)]) if d] if SPECS else []
        for doc in docs:
            if doc["name"] == "wireframe.json" and os.path.exists(f"{doc['base']}/elements.json"):
                for item in (load_json(f"{doc['base']}/elements.json") or {}).get("elements", []):
                    ELEMENTS[service][item.get("element_ref")] = item
    own = f"{'/'.join(path.split('/')[:3])}/elements.json"
    mine = {i.get("element_ref"): i for i in (load_json(own) or {}).get("elements", [])} if service and os.path.exists(own) else {}
    return {**ELEMENTS[service], **mine}


for sd in feature_glob("screen-description.md"):
    all_elements = elements_at(sd)
    base = os.path.dirname(sd)
    text = open(sd, encoding="utf-8").read()
    has_elements = os.path.exists(os.path.join(base, "elements.json"))
    current = (load_json(os.path.join(base, "wireframe.json")) or {}).get("version") if os.path.exists(os.path.join(base, "wireframe.json")) else None
    images = set(os.listdir(os.path.join(base, "assets", "wireframes"))) if os.path.isdir(os.path.join(base, "assets", "wireframes")) else set()
    for section in re.split(r"\n(?=## SCR-)", text)[1:]:
        scr = section[3:10]
        main, _, removed = section.partition("에서 삭제된 요소")
        versions_in_rows = set()
        for row in re.findall(r"^\|(.+)\|\s*$", main, re.M):
            cells = [c.strip() for c in row.split("|")]
            if len(cells) == 4 and re.fullmatch(r"[\d]+(?:-\d+)*", cells[1]):
                label, key = cells[0], cells[1]
                m = re.match(r"(v\d+\.\d+\.\d+-\d+) ", label)
                if m:
                    versions_in_rows.add(m.group(1))
                ref = f"{scr}#{key}"
                item = all_elements.get(ref)
                if has_elements and not item:
                    err(f"{sd}: {ref} elements.json에 없음")
                elif item and item.get("status") == "removed":
                    err(f"{sd}: {ref} 삭제 요소가 본 표에 있음")
        for row in re.findall(r"^\|(.+)\|\s*$", removed, re.M):
            cells = [c.strip() for c in row.split("|")]
            if len(cells) >= 3 and re.fullmatch(r"[\d]+(?:-\d+)*", cells[1]):
                ref = f"{scr}#{cells[1]}"
                item = all_elements.get(ref)
                if not item or item.get("status") != "removed" or not item.get("removed_in"):
                    err(f"{sd}: {ref} 삭제 표와 elements.json 상태 불일치")
        for ver in versions_in_rows:
            if current and document_key(ver) and document_key(current) and document_key(ver) >= document_key(current):
                err(f"{sd}: {scr} 번호 열의 이전 버전 표기 {ver}가 현재 버전 {current}보다 이전이 아님")
        for image in images:
            m = re.fullmatch(re.escape(scr) + r"-(v\d+\.\d+\.\d+-\d+)\.png", image)
            if m and m.group(1) not in versions_in_rows:
                err(f"{sd}: {image} 해당 버전 번호를 쓰는 행이 없음 (삭제 대상)")

ELEMENT_NODE_KEY = re.compile(r"node_ids?$|^marker_scope|^source_page$")


def element_node_keys(value):
    """elements.json 안의 화면요소 단위 Figma 노드 기록 키를 찾는다."""
    if isinstance(value, dict):
        found = {k for k in value if ELEMENT_NODE_KEY.search(k)}
        for v in value.values():
            found |= element_node_keys(v)
        return found
    if isinstance(value, list):
        return set().union(*(element_node_keys(v) for v in value)) if value else set()
    return set()


NODE_ID_TEXT = re.compile(r"(?<![0-9A-Za-z_.])\d+:\d+(?![0-9A-Za-z_]|\.\d)")
NODE_ID_URL = re.compile(r"node-id=(\d+(?:-|:|%3A)\d+)", re.I)


def element_node_texts(value):
    """elements.json 문자열 값에 남은 Figma node ID(예: 3347:146, URL의 node-id=3347-146)를 찾는다."""
    if isinstance(value, dict):
        return set().union(*(element_node_texts(v) for v in value.values())) if value else set()
    if isinstance(value, list):
        return set().union(*(element_node_texts(v) for v in value)) if value else set()
    if isinstance(value, str):
        return set(NODE_ID_TEXT.findall(value)) | set(NODE_ID_URL.findall(value))
    return set()


for path in feature_glob("elements.json"):
    data = load_json(path) or {}
    for key in ("reference_rule", "label_rule"):
        if key in data:
            err(f"{path}: 규칙 설명문 {key}는 AGENTS에만 기록")
    node_keys = element_node_keys(data)
    if node_keys:
        err(f"{path}: 화면요소 단위 Figma 노드 기록 ({', '.join(sorted(node_keys))}). 노드 ID는 wireframe.json·assets[]에만 기록")
    node_texts = element_node_texts(data)
    if node_texts:
        err(f"{path}: 문자열 값에 Figma node ID 기록 ({', '.join(sorted(node_texts))}). 노드 ID는 wireframe.json·assets[]에만 기록")
    for item in data.get("unmarked_descriptions", []):
        source = item.get("description_source")
        if source is not None and not document_key(source):
            err(f"{path}: {item.get('screen_id')} {item.get('name')} description_source 버전 형식 오류 ({source})")
    for item in data.get("elements", []):
        ref = item.get("element_ref")
        if "revisions" in item:
            err(f"{path}: {ref} revisions[] 대신 previous_versions[] 사용")
        source = item.get("description_source")
        if source is not None and not document_key(source):
            err(f"{path}: {ref} description_source 버전 형식 오류 ({source})")
        keys = []
        for prev in item.get("previous_versions", []):
            pv = prev.get("version")
            if not document_key(pv):
                err(f"{path}: {ref} previous_versions 버전 형식 오류 ({pv})")
                continue
            if document_key(source) and document_key(pv) >= document_key(source):
                err(f"{path}: {ref} previous_versions {pv}가 설명 출처 버전 {source}보다 이전이 아님")
            keys.append(document_key(pv))
        if keys != sorted(keys, reverse=True):
            err(f"{path}: {ref} previous_versions[]는 최신 순으로 기록")

CANCELED = (load_json("registry/canceled.json") or {}).get("versions", [])
EVERYWHERE = {i.get("element_ref") for p in feature_glob("elements.json") for i in (load_json(p) or {}).get("elements", [])}


def missing_element(path, ref, text):
    """다른 버전에 있는 요소면 그 버전에서 화면이 빠진 것이므로 경고, 어디에도 없으면 오류"""
    (warn if ref in EVERYWHERE or CANCELED or not path.startswith("features/") else err)(text + (" (이 버전에서 없어진 화면. 참조를 고칠지 확인)" if ref in EVERYWHERE else ""))


for path in feature_glob("elements.json"):
    known = elements_at(path)
    for item in (load_json(path) or {}).get("elements", []):
        if item.get("replaced_by") and item["replaced_by"] not in known:
            missing_element(path, item["replaced_by"], f"{path}: {item.get('element_ref')} replaced_by 대상 없음 ({item['replaced_by']})")

# 8. 문서 속 ID·화면요소 참조
def registry_items(name):
    data = load_json(f"registry/{name}.json") or {}
    return next((v for v in data.values() if isinstance(v, list)), [])


REG_FEATURES = {i["feature_id"]: i for i in registry_items("features")}
REG_SCREENS = SPECS.screens if SPECS else {}
REG_DOCUMENTS = SPECS.documents if SPECS else set()


ID_PATTERNS = (("FEAT", REG_FEATURES), ("SCR", REG_SCREENS), ("DOC", REG_DOCUMENTS))
for path in md_files + sorted(glob.glob("**/*.json", recursive=True)):
    text = open(path, encoding="utf-8").read()
    for prefix, reg in ID_PATTERNS:
        for ident in sorted(set(re.findall(prefix + r"-\d{3}(?!\d)", text))):
            if ident not in reg:
                err(f"{path}: 레포에 없는 ID 언급 ({ident})")
    if re.search(r"UPD-\d", text) and not path.startswith("updates/") and path != "AGENTS.md":
        err(f"{path}: 삭제된 업데이트 ID(UPD) 언급")
    if path.endswith(".md"):
        for ref in sorted(set(re.findall(r"SCR-\d{3}#\d+(?:-\d+)*", text))):
            item = elements_at(path).get(ref)
            if not item:
                missing_element(path, ref, f"{path}: 화면요소 참조 {ref}가 elements.json에 없음")
            elif item.get("status") == "removed" and path.endswith("spec.md"):
                warn(f"{path}: 기능명세가 삭제된 요소 {ref} 참조")

# 9. 버전 배지·전면 개편 표기
for md in sorted(feature_glob("spec.md") + feature_glob("policies/*.md")):
    text = open(md, encoding="utf-8").read()
    current = service_key(service_of(front_matter(md).get("version") or ""))
    intro = re.search(r"도입: (v\d+\.\d+\.\d+)", text)
    revamp = re.search(r"전면 개편: (v\d+\.\d+\.\d+)", text)
    base = (revamp or intro).group(1) if (revamp or intro) else None
    if base and current and service_key(base) > current:
        err(f"{md}: 도입·전면 개편 버전 {base}가 문서 버전보다 뒤")
    for badge in re.findall(r"^\s*(?:[-*]|\d+\.|\|)\s*`(v\.?\d[\w.]*)`", text, re.M):
        if not service_key(badge):
            err(f"{md}: 배지 버전 형식 오류 ({badge})")
        elif base and service_key(badge) <= service_key(base):
            err(f"{md}: 배지 {badge}가 기준 버전 {base} 이후가 아님 (도입·개편 버전 항목은 배지 없음)")
        elif current and service_key(badge) > current:
            err(f"{md}: 배지 {badge}가 문서 버전보다 뒤 (문서 버전 갱신 필요)")

# 10. 기능 폴더·버전 폴더·결정 기록 파일
for path in sorted(glob.glob("features/*")):
    m = FOLDER.fullmatch(os.path.basename(path))
    if not m or not os.path.isdir(path):
        err(f"{path}: 기능 폴더 이름 형식 오류 (FEAT-번호-영문이름, 영문 1~3단어)")
    elif re.search(r"-v\d+(?:-|$)", path):
        err(f"{path}: 기능 폴더 이름에 버전 사용 금지")
    elif REG_FEATURES.get(m.group(1), {}).get("path") != f"{path}/":
        err(f"{path}: 색인의 기능 경로와 다름")
    for inside in sorted(glob.glob(f"{path}/*")):
        if not os.path.isdir(inside) or not service_key(os.path.basename(inside)):
            err(f"{inside}: 기능 폴더에는 서비스 버전 폴더만 둠 (문서는 <기능 폴더>/<서비스 버전>/에 배치)")
        elif not os.path.exists(f"{inside}/manifest.json"):
            err(f"{inside}: manifest.json 없음")
for fid, item in REG_FEATURES.items():
    if re.search(r"v\.?\d", item.get("title", "")):
        err(f"registry/features.json: {fid} 기능명에 버전 사용 금지 ({item['title']})")
    name = os.path.basename((item.get("path") or "").rstrip("/"))
    if not FOLDER.fullmatch(name) or not name.startswith(fid):
        err(f"registry/features.json: {fid} 경로 형식 오류 ({item.get('path')})")
for path in glob.glob("decisions/*.md"):
    if f"features/{os.path.basename(path)[:-3]}/" not in {i.get("path") for i in REG_FEATURES.values()}:
        err(f"{path}: 색인에 없는 기능의 결정 기록")
    elif not open(path, encoding="utf-8").read().strip():
        err(f"{path}: 빈 결정 기록 (기록할 결정이 있을 때만 생성)")
for sid, owners in REG_SCREENS.items():
    if len(owners) > 1:
        err(f"{sid}: 여러 기능이 같은 화면 ID를 사용함 ({', '.join(sorted(owners))})")

# 11. 기능 manifest·front matter·이미지 기록
def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return tuple(int.from_bytes(head[i:i + 4], "big") for i in (16, 20)) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


ASSET_KEYS = ("path", "source_url", "source_node_id", "captured_at", "width", "height")
for path in sorted(feature_glob("manifest.json") + glob.glob("updates/*/manifest.json")):
    data = load_json(path) or {}
    base = os.path.dirname(path)
    for asset in data.get("assets", []):
        missing = [k for k in ASSET_KEYS if k not in asset]
        if missing:
            err(f"{path}: {asset.get('path')} 수집 정보 누락 ({', '.join(missing)})")
        image = os.path.join(base, asset.get("path", ""))
        if image.endswith(".png") and os.path.exists(image):
            size = png_size(image)
            if size and (asset.get("width"), asset.get("height")) != size:
                err(f"{path}: {asset['path']} 기록 크기 {asset.get('width')}x{asset.get('height')}와 실제 {size[0]}x{size[1]} 불일치")
    if not path.startswith("features/"):
        continue
    fid = data.get("feature_id")
    for ref in data.get("planning_refs", []):
        if ref.get("document_id") not in REG_DOCUMENTS or "path" in ref:
            err(f"{path}: planning_refs {ref.get('document_id')} 오류 (레포에 있는 문서 ID·type만 기록)")
    for image in glob.glob(os.path.join(base, "assets", "wireframes", "**", "*.png"), recursive=True):
        name = os.path.basename(image)
        if name == "overview.png":
            continue
        m = re.fullmatch(r"(SCR-\d{3})(?:-[a-z0-9.-]+)?\.png", name)
        if not m:
            err(f"{image}: 이미지 파일명 규칙 위반 (<SCR-ID>.png·<SCR-ID>-<state-name>.png·overview.png)")
        elif fid not in REG_SCREENS.get(m.group(1), set()):
            err(f"{image}: 다른 기능 화면({m.group(1)})의 이미지")

for md in sorted(feature_glob("*.md") + feature_glob("policies/*.md") + glob.glob("updates/*/*.md")):
    fm = front_matter(md)
    if not fm.get("document_id"):
        continue
    if md.startswith("features/") and fm.get("feature_id") and f"/{fm['feature_id']}-" not in md:
        err(f"{md}: front matter feature_id {fm['feature_id']}가 폴더와 다름")

# 12. 취소한 서비스 버전
for item in CANCELED:
    name = item.get("service_version")
    if not service_key(name) or not item.get("reason"):
        err(f"registry/canceled.json: {name} 기록 오류 (service_version·reason 필요)")
    for path in glob.glob(f"updates/{name}/*.md") + glob.glob(f"features/*/{name}/**/*.md", recursive=True):
        if not re.search(r"^> \*\*취소\*\*", open(path, encoding="utf-8").read(), re.M):
            err(f"{path}: 취소한 서비스 버전인데 상단에 취소 표시 없음 (취소하려면 manage_docs.py cancel 사용. 이미 취소한 버전에 새로 들어온 문서면 기획 담당자가 정한 새 번호의 폴더로 옮김)")
dropped = {i.get("service_version") for i in CANCELED}

# 13. 서비스 버전별 기준 문서
for path in md_files:
    m = PLACE.fullmatch(path)
    if (m or path.startswith("updates/")) and (m.group(3) if m else path.split("/")[1]) not in dropped and re.search(r"^> \*\*취소\*\*", open(path, encoding="utf-8").read(), re.M):
        err(f"{path}: 취소하지 않은 서비스 버전에 취소 표시가 있음")
if SPECS and not [e for e in errors if "JSON" in e or "문서 버전 형식" in e]:
    from build_versions import outdated
    from doc_files import other_version_links
    for did, docs in sorted(SPECS.contents.items()):
        if len({d["name"] for d in docs}) > 1 or did in SPECS.plans:
            err(f"{did}: 서로 다른 문서가 같은 ID를 사용함 ({', '.join(d['path'] for d in docs)}). 나중에 만든 문서에 새 ID 부여 (build_versions.py --next-ids)")
        for a, b in zip(docs, docs[1:]):
            if a["service"] == b["service"] and a["name"] == b["name"]:
                err(f"{b['path']}: {a['path']}와 같은 문서 ID가 {a['service']}에 둘 있음")
        for doc in docs:
            if not document_key(doc["version"]):
                err(f"{doc['path']}: 문서 버전 형식 오류 ({doc['version']})")
            elif service_key(service_of(doc["version"])) > service_key(doc["service"]):
                err(f"{doc['path']}: 문서 버전 {doc['version']}이 폴더의 서비스 버전 {doc['service']}보다 뒤")
            elif doc["service"] not in dropped and service_of(doc["version"]) != doc["service"]:
                # 그 버전만 수정하거나 복원하며 기존 내용을 남긴 문서만 앞 버전 번호를 유지
                past = [d for d in docs if service_key(d["service"]) < service_key(doc["service"])]
                if not past and service_of(doc["version"]) not in dropped:
                    err(f"{doc['path']}: 문서 버전 {doc['version']}이 폴더의 서비스 버전과 다름")
            ended = doc["service"] not in dropped and SPECS.resolve(did, doc["service"]) is None
            if doc["name"].endswith(".md") and ended != bool(re.search(r"^> \*\*(폐기|삭제)\*\*", SPECS.text(doc["path"]), re.M)) and doc["service"] not in dropped:
                err(f"{doc['path']}: 상단의 폐기·삭제 표시와 manifest.json 기록이 다름 (manage_docs.py 사용)")
            if doc["name"].endswith(".md") and doc["service"] not in dropped:
                for raw, _, right in other_version_links(SPECS, doc["path"], doc["service"]):
                    if right and os.path.exists(right):
                        warn(f"{doc['path']}: 링크 {raw}가 {doc['service']}의 기준 문서({right})가 아님. build_versions.py 실행")
                text = open(doc["path"], encoding="utf-8").read()
                for name in sorted(dropped):
                    if re.search(rf"`{re.escape(name)}`|(?:도입|전면 개편): {re.escape(name)}(?!\d)", text):
                        warn(f"{doc['path']}: 취소한 서비스 버전 {name} 표기가 남아 있음. 취소한 내용을 뺄지 확인")
                if doc["name"] == "screen-description.md":
                    for named in sorted(set(re.findall(r"최신 원문\((v[\d.]+-\d+)\)", text)) - {doc["version"]}):
                        warn(f"{doc['path']}: 본문의 「최신 원문({named})」이 문서 버전 {doc['version']}과 다름")
    for fid, ends in SPECS.deprecated.items():
        for service, note in ends.items():
            if not note.get("reason"):
                err(f"{note['path']}: deprecated.reason 없음")
            if note.get("replaced_by") and note["replaced_by"] not in REG_FEATURES:
                err(f"{note['path']}: replaced_by 기능 없음 ({note['replaced_by']})")
    for doc in {id(d): d for docs in SPECS.contents.values() for d in docs}.values():
        if doc["name"] == "screen-description.md" and not os.path.exists(f"{doc['base']}/wireframe.json") or doc["name"] == "wireframe.json" and not os.path.exists(f"{doc['base']}/screen-description.md"):
            err(f"{doc['base']}: 화면 설명과 와이어프레임은 같은 버전 폴더에 함께 둠")
    stale = outdated()
    if stale:
        err(f"versions/: 문서와 다른 목록 ({', '.join(stale[:3])}). python3 scripts/build_versions.py 실행")
if os.path.exists("policies"):
    err("policies/: 정책은 담당 기능 폴더의 policies/에 배치 (담당 기능이 없으면 FEAT-012-common)")

for w in warnings:
    print(f"경고: {w}")
for e in errors:
    print(f"오류: {e}")
print(f"검사 완료: 오류 {len(errors)}건, 경고 {len(warnings)}건")
sys.exit(1 if errors else 0)
