#!/usr/bin/env python3
"""Folioo 기획 레포의 AGENTS 기준 정합성을 읽기 전용으로 검사한다.

사용: python3 scripts/check_specs.py
오류가 있으면 종료 코드 1. 파일을 수정하지 않는다.
"""
import glob
import json
import os
import re
import subprocess
import sys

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
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---\n"):
        return {}
    block = text.split("---", 2)[1]
    return {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+):\s*(.*)$", block, re.M)}


SCREEN_VERSION = re.compile(r"v\.(\d+)([A-Z]?)\.(\d+)")


def version_key(value):
    """업데이트 순서(숫자 → 접미사 없음·A·B …) 다음 순번 순으로 비교할 키."""
    m = SCREEN_VERSION.fullmatch(value or "")
    if not m:
        return None
    return (int(m.group(1)), m.group(2), int(m.group(3)))


def is_commit(ref):
    out = subprocess.run(["git", "cat-file", "-t", ref], capture_output=True, text=True)
    return out.stdout.strip() == "commit"


# 1. JSON 형식
for path in sorted(glob.glob("**/*.json", recursive=True)):
    load_json(path)

# 2. 상대 링크
md_files = sorted(set(glob.glob("**/*.md", recursive=True)))
for md in md_files:
    text = open(md, encoding="utf-8").read()
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^[a-z]+:", link) or link.startswith("#"):
            continue
        target = os.path.normpath(os.path.join(os.path.dirname(md), link.split("#")[0]))
        if not os.path.exists(target):
            err(f"{md}: 상대 링크 대상 없음 ({link})")

# 3. registry 경로·ID
registry_updates = set()
for name in ("updates", "features", "screens", "documents"):
    data = load_json(f"registry/{name}.json") or {}
    items = next((v for v in data.values() if isinstance(v, list)), [])
    id_key = {"updates": "update_id", "features": "feature_id", "screens": "screen_id", "documents": "document_id"}[name]
    seen = set()
    for item in items:
        ident = item.get(id_key)
        if ident in seen:
            err(f"registry/{name}.json: 중복 ID {ident}")
        seen.add(ident)
        for key, value in item.items():
            if key.endswith("path") and value and not os.path.exists(value):
                err(f"registry/{name}.json: {ident} 경로 없음 ({value})")
    if name == "updates":
        registry_updates = seen

# 4. 업데이트 manifest
for path in sorted(glob.glob("updates/*/manifest.json")):
    data = load_json(path) or {}
    for feature in data.get("features", []):
        fid = feature.get("feature_id")
        ref = (feature.get("inherited_from") or {}).get("ref")
        if ref and not is_commit(ref):
            err(f"{path}: {fid} 계승 커밋 없음 ({ref})")
        for change in feature.get("changes", []):
            if "base_commit" in change:
                err(f"{path}: {fid} changes[]에 삭제된 base_commit 기록")
            if change.get("pull_request") is None:
                warn(f"{path}: {fid} pull_request 미기록 ({change.get('summary', '')[:30]})")
            for doc in change.get("documents", []):
                if not os.path.exists(doc.get("path", "")):
                    err(f"{path}: {fid} 변경 문서 경로 없음 ({doc.get('path')})")
    for asset in data.get("assets", []):
        if "sha256" in asset:
            err(f"{path}: assets[]에 삭제된 레포 파일 해시 기록 ({asset.get('path')})")

# 5. 기능 manifest·문서 버전·이미지 기록
for path in sorted(glob.glob("features/*/manifest.json")):
    data = load_json(path) or {}
    base = os.path.dirname(path)
    fid = data.get("feature_id")
    if "version_policy" in data:
        err(f"{path}: 삭제된 version_policy 기록")
    if not data.get("last_changed_update_id"):
        err(f"{path}: last_changed_update_id 없음")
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
        if doc_path.endswith(".md"):
            doc_version = front_matter(doc_path).get("version", "__none__")
        elif doc_path.endswith(".json"):
            doc_version = (load_json(doc_path) or {}).get("version", "__none__")
        else:
            doc_version = "__none__"
        if doc_version == "null":
            doc_version = None
        if doc_version != "__none__" and doc_version != doc.get("version"):
            err(f"{path}: {did} version 불일치 (manifest {doc.get('version')}, 문서 {doc_version})")
        if doc.get("type") in ("screen-description", "wireframe"):
            for key in ("source_version", "wireframe_version"):
                if key in doc:
                    err(f"{path}: {did} 화면설계서 버전을 {key}로 반복 기록 (version 하나만 사용)")
            ver = doc.get("version")
            if ver is not None and not SCREEN_VERSION.fullmatch(ver):
                err(f"{path}: {did} 화면설계서 버전 형식 오류 ({ver}, v.<업데이트>.<순번>)")
    sd_path, wf_path = os.path.join(base, "screen-description.md"), os.path.join(base, "wireframe.json")
    if os.path.exists(sd_path) and os.path.exists(wf_path):
        sd_fm = front_matter(sd_path)
        wf_data = load_json(wf_path) or {}
        if "version_policy" in wf_data:
            err(f"{wf_path}: 삭제된 version_policy 기록")
        wf_version = wf_data.get("version")
        m = SCREEN_VERSION.fullmatch(sd_fm.get("version") or "")
        if m:
            expected = f"UPD-{int(m.group(1)):03d}{m.group(2)}"
            if sd_fm.get("update_id") != expected:
                err(f"{sd_path}: update_id {sd_fm.get('update_id')}가 화면설계서 버전 {sd_fm.get('version')}의 업데이트 {expected}와 다름")
        if sd_fm.get("version") != wf_version:
            err(f"{sd_path}: version {sd_fm.get('version')}와 wireframe.json version {wf_version} 불일치 (같은 화면설계서 버전 사용)")
        figma = wf_data.get("figma") or {}
        pages = [figma["page"]] if figma.get("page") else figma.get("pages", [])
        page_versions = [m.group(0) for m in (SCREEN_VERSION.match(p.get("name", "")) for p in pages) if m]
        latest_page = max(page_versions, key=version_key) if page_versions else None
        if latest_page and latest_page != wf_version:
            err(f"{wf_path}: version {wf_version}와 연결한 최신 Figma 페이지 버전 {latest_page} 불일치")
        if "revisions" in wf_data:
            err(f"{wf_path}: revisions[] 대신 previous_versions[] 사용")
        prev_keys = []
        for prev in wf_data.get("previous_versions", []):
            pv = prev.get("version")
            if not version_key(pv):
                err(f"{wf_path}: previous_versions 버전 형식 오류 ({pv})")
                continue
            if version_key(wf_version) and version_key(pv) >= version_key(wf_version):
                err(f"{wf_path}: previous_versions {pv}가 현재 버전 {wf_version}보다 이전이 아님")
            prev_keys.append(version_key(pv))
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

# 6. 문서 front matter update_id·도입 표기
for md in sorted(glob.glob("features/*/*.md") + glob.glob("features/*/policies/*.md") + glob.glob("policies/*.md")):
    fm = front_matter(md)
    if "version_policy" in fm:
        err(f"{md}: front matter에 삭제된 version_policy 기록")
    uid = fm.get("update_id")
    if uid and uid not in registry_updates:
        err(f"{md}: front matter update_id가 색인에 없음 ({uid})")
    kind = fm.get("document_type")
    if kind in ("feature-spec", "feature-policy", "common-policy") or md.endswith("/spec.md"):
        if not re.search(r"^- 도입: v\.", open(md, encoding="utf-8").read(), re.M):
            err(f"{md}: 상단 「도입: v.N」 표기 없음")

# 7. 화면 설명 ↔ elements.json·이전 버전 이미지
all_elements = {}
for path in glob.glob("features/*/elements.json"):
    for item in (load_json(path) or {}).get("elements", []):
        all_elements[item.get("element_ref")] = item

for sd in sorted(glob.glob("features/*/screen-description.md")):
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
                m = re.match(r"(v\.\d+[A-Z]?\.\d+) ", label)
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
            if current and version_key(ver) and version_key(current) and version_key(ver) >= version_key(current):
                err(f"{sd}: {scr} 번호 열의 이전 버전 표기 {ver}가 현재 버전 {current}보다 이전이 아님")
        for image in images:
            m = re.fullmatch(re.escape(scr) + r"-v(\d+[A-Z]?\.\d+)\.png", image)
            if m and f"v.{m.group(1)}" not in versions_in_rows:
                err(f"{sd}: {image} 해당 버전 번호를 쓰는 행이 없음 (삭제 대상)")

for path in glob.glob("features/*/elements.json"):
    data = load_json(path) or {}
    for key in ("reference_rule", "label_rule"):
        if key in data:
            err(f"{path}: 규칙 설명문 {key}는 AGENTS에만 기록")
    for item in data.get("elements", []):
        ref = item.get("element_ref")
        if "revisions" in item:
            err(f"{path}: {ref} revisions[] 대신 previous_versions[] 사용")
        source = item.get("description_source")
        if item.get("status") != "removed" and source and item.get("source_page") and source != item.get("source_page"):
            err(f"{path}: {ref} 기본 칸 노드 버전 {item.get('source_page')}와 설명 출처 {source} 불일치")
        keys = []
        for prev in item.get("previous_versions", []):
            pv = prev.get("version")
            if not version_key(pv):
                err(f"{path}: {ref} previous_versions 버전 형식 오류 ({pv})")
                continue
            if version_key(item.get("source_page")) and version_key(pv) >= version_key(item.get("source_page")):
                err(f"{path}: {ref} previous_versions {pv}가 기본 칸 버전보다 이전이 아님")
            keys.append(version_key(pv))
        if keys != sorted(keys, reverse=True):
            err(f"{path}: {ref} previous_versions[]는 최신 순으로 기록")

for ref, item in all_elements.items():
    target = item.get("replaced_by")
    if target and target not in all_elements:
        err(f"elements.json: {ref} replaced_by 대상 없음 ({target})")

for w in warnings:
    print(f"경고: {w}")
for e in errors:
    print(f"오류: {e}")
print(f"검사 완료: 오류 {len(errors)}건, 경고 {len(warnings)}건")
sys.exit(1 if errors else 0)
