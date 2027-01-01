#!/usr/bin/env python3
"""문서 삭제·이동, 기능 폐기, 복원, 버전 번호 변경, 서비스 버전 취소를 처리한다. 버전과 이유는 기획 담당자가 정한 값을 쓴다.

문서 삭제:            python3 scripts/manage_docs.py remove DOC-046 v3.2.0
기능 폐기:            python3 scripts/manage_docs.py deprecate FEAT-011 v4.0.0 --reason "이유" [--replaced-by FEAT-013]
정책의 담당 변경:     python3 scripts/manage_docs.py move DOC-011 FEAT-012 v4.0.0
삭제·폐기 번복, 복원: python3 scripts/manage_docs.py restore FEAT-011 v5.0.0
취소한 기획 재개:     python3 scripts/manage_docs.py restore FEAT-013 v4.1.0 --from v4.0.0   (전체는 ID 대신 all)
바꾸지 않기로 함:     python3 scripts/manage_docs.py drop DOC-013 v4.0.0
서비스 버전 옮기기:   python3 scripts/manage_docs.py renumber v4.0.0 v3.2.0 [--only FEAT-013]
서비스 버전 취소:     python3 scripts/manage_docs.py cancel v4.0.0 --reason "이유"

지정한 서비스 버전의 폴더만 바꾸므로 앞 버전의 문서는 그대로다. 사람이 확인할 내용은 「확인 필요」로 출력한다.
"""
import argparse
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doc_files import all_or_nothing, broken_links, copy_doc, delete_doc, finish, link_to, is_new, manifest_of, mark, other_version_links, published, read_json, save_manifest, target_of, unmark, write, write_json, LINK, OUTSIDE  # noqa: E402
from versioning import PLACE, SCREEN, Specs, git, plain, run, service_key, service_of  # noqa: E402


def usable(specs, service):
    if not service_key(service):
        sys.exit(f"서비스 버전 형식 오류: {service}")
    if service in specs.canceled:
        sys.exit(f"{service}은 취소된 서비스 버전. 번호를 다시 쓰지 않음")


def folder_of(specs, fid, service):
    return f"{specs.features[fid]['path']}{service}"


def group(specs, doc, service):
    """화면 설명과 와이어프레임은 함께 다룬다."""
    return [d for did in specs.contents if (d := specs.resolve(did, service)) and (d == doc or doc["name"] in SCREEN and d["name"] in SCREEN and d["base"] == doc["base"])]


def dead_links(specs, service):
    """그 서비스 버전에 없는 문서로 가는 링크"""
    return {(d["path"], target) for did in specs.contents if (d := specs.resolve(did, service)) and d["path"].endswith(".md") for _, target, right in other_version_links(specs, d["path"], service) if not right}


def remove(specs, did, service):
    usable(specs, service)
    doc = specs.resolve(did, service)
    if not doc:
        sys.exit(f"{service}에 {did} 문서가 없음")
    if doc["name"] in SCREEN + ("spec.md",):
        sys.exit("기능명세·화면 문서는 하나씩 삭제하지 않음. 기능을 없애려면 deprecate, 이 버전에서 바꾸지 않기로 했으면 drop 사용")
    share = [s for s in specs.sharing(doc) if service_key(s) > service_key(service)]
    base = folder_of(specs, doc["feature"], service)
    if doc["service"] == service and is_new(doc, published()):
        delete_doc(specs, doc)
    elif doc["service"] == service and doc["path"].endswith(".md"):
        mark(doc["path"], "삭제", f"{specs.features[doc['feature']]['title']}에서 더 이상 쓰지 않음")
    data = manifest_of(base, doc["feature"])
    write_json(f"{base}/manifest.json", {**data, "removed": sorted({*data.get("removed", []), did})})
    print(f"{did} ({doc['name']}): {service}부터 없음" + (f". 이 문서를 쓰던 {', '.join(share)}에서도 없음" if share else ""))


def deprecate(specs, fid, service, reason, replaced):
    usable(specs, service)
    docs = [d for did in specs.contents if (d := specs.resolve(did, service)) and d["feature"] == fid]
    if not docs:
        sys.exit(f"{service}에 {fid} 기획이 없음")
    for doc in docs:
        # 이 버전에서 고치던 문서는 지우지 않고 표시만 해서, 번복하면 그대로 돌아옴
        if doc["service"] == service and doc["path"].endswith(".md"):
            mark(doc["path"], "폐기", reason)
    base = folder_of(specs, fid, service)
    note = {"reason": reason, **({"replaced_by": replaced} if replaced else {})}
    write_json(f"{base}/manifest.json", {**manifest_of(base, fid), "deprecated": note})
    now = Specs()
    print(f"{fid}: {service}부터 폐기")
    for s in now.services:
        if service_key(s) > service_key(service) and s not in now.canceled:
            left = [d for did in now.contents if (d := now.resolve(did, s)) and d["feature"] == fid]
            lost = [d["name"] for did in specs.contents if (d := specs.resolve(did, s)) and d["feature"] == fid and not now.resolve(did, s)]
            if left and lost:
                print(f"확인 필요: {s}은 이 기능의 {', '.join(d['name'] for d in left)}을 따로 둔 버전이라 계속 남고, {', '.join(lost)}은 없어짐. {s}에서도 쓰면 restore {fid} {s}, 쓰지 않으면 deprecate {fid} {s} 실행")


def restore(specs, ident, service, source):
    usable(specs, service)
    is_feature = ident.startswith("FEAT")
    if ident == "all" and not source:
        sys.exit("all은 --from <취소한 버전>과 함께 사용")
    one = next(iter(specs.contents.get(ident, [])), {})

    def mine(d):
        """복원할 문서. 화면 설명과 와이어프레임은 함께 복원"""
        return ident == "all" or d["feature"] == ident if ident == "all" or is_feature else d["id"] == ident or one.get("name") in SCREEN and d["name"] in SCREEN and d["feature"] == one["feature"]
    if source:
        if source not in specs.canceled:
            sys.exit(f"{source}은 취소한 서비스 버전이 아님")
        from_canceled(specs, mine, ident, service, source)
        return
    # 같은 버전에서 한 삭제·폐기는 기록만 없앰
    undone = False
    for fid in specs.features:
        base = folder_of(specs, fid, service)
        data = manifest_of(base, fid)
        here = [d for group_ in specs.contents.values() for d in group_ if d["base"] == base and mine(d) and d["path"].endswith(".md")]
        if is_feature and fid == ident and data.pop("deprecated", None):
            for doc in here:
                unmark(doc["path"])
            save_manifest(base, data)
            undone = True
        elif not is_feature and os.path.exists(f"{base}/manifest.json") and ident in read_json(f"{base}/manifest.json").get("removed", []):
            for doc in here:
                unmark(doc["path"])
            data = read_json(f"{base}/manifest.json")
            data["removed"] = [d for d in data["removed"] if d != ident]
            if not data["removed"]:
                del data["removed"]
            save_manifest(base, data)
            undone = True
    now = Specs()
    back = []
    for did, docs in now.contents.items():
        past = [d for d in docs if service_key(d["service"]) < service_key(service) and d["service"] not in now.canceled]
        if past and mine(past[-1]) and not now.resolve(did, service) and (not is_feature or not now.removed.get(did)):
            made = copy_doc(now, past[-1], folder_of(now, past[-1]["feature"], service))
            if made["path"].endswith(".md"):
                unmark(made["path"])
            back.append(past[-1]["name"])
    if not back and not undone:
        sys.exit(f"{ident}는 {service}에 이미 있거나, 되살릴 이전 내용이 없음. 취소한 기획이면 --from <취소한 버전> 사용")
    after = Specs()
    found = [d for did in after.contents if (d := after.resolve(did, service)) and mine(d)]
    if not found:
        sys.exit(f"{ident}: {service}에 되살릴 수 없음. 기능이 {service}에서 폐기된 상태면 기능 ID로 복원하고, 처음 만든 버전에서 삭제한 문서면 이전 커밋에서 내용을 가져와야 함")
    print(f"{ident}: {service}부터 다시 있음. 기준 문서: {', '.join(f"{d['name']} {d['version']}" for d in found)}")


def since_canceled(specs, doc, service):
    """취소한 문서를 만든 뒤 지금까지 바뀌어, 재개한 문서에 빠지는 내용"""
    now = specs.resolve(doc["id"], service)
    first = git("log", "--diff-filter=A", "--format=%H", "--", doc["path"]).split()
    if not now or not first:
        return []
    then = Specs(first[-1])
    past = [d for d in then.contents.get(doc["id"], []) if service_key(d["service"]) < service_key(doc["service"]) and d["service"] not in then.canceled]
    if not past or not doc["path"].endswith(".md"):
        return [f"확인 필요: {doc['name']}은 취소한 문서를 만든 뒤 {now['service']}에서 바뀜 ({now['path']}). 재개한 문서에 넣을지 확인"] if past and past[-1]["path"] != now["path"] else []
    old, new, mine = (plain(x).split("\n") for x in (then.text(past[-1]["path"]), specs.text(now["path"]), specs.text(doc["path"])))
    added = [x for x in new if x.strip() and x not in old and x not in mine]
    gone = [x for x in old if x.strip() and x not in new and x in mine]
    if not added and not gone:
        return []
    rows = [f"    + {x[:150]}" for x in added[:20]] + [f"    - {x[:150]}" for x in gone[:20]]
    more = len(added) + len(gone) - len(rows)
    return ["\n".join([f"확인 필요: {doc['name']}은 취소한 문서를 만든 뒤 {now['path']}에서 바뀜. 아래 내용이 재개한 문서에 없음. 넣을지 기획 담당자에게 확인"] + rows + ([f"    그 밖에 {more}줄"] if more else []))]


def from_canceled(specs, mine, ident, service, source):
    """취소한 버전의 폴더에서 그 버전이 바꾼 문서를 복사한다."""
    docs = [d for group_ in specs.contents.values() for d in group_ if d["service"] == source and mine(d)]
    plans = [d for d in specs.plans.values() if d["service"] == source] if ident == "all" else []
    if not docs and not plans:
        sys.exit(f"취소한 {source}에 {ident} 문서가 없음")
    taken = [d["name"] for d in docs if os.path.exists(f"{folder_of(specs, d['feature'], service)}/{d['name']}")] + ([f"updates/{service}"] if plans and os.path.exists(f"updates/{service}") else [])
    if taken:
        sys.exit(f"{service}에 이미 {', '.join(taken)}이 있음. 덮어쓰지 않음. {source} 폴더의 내용 중 필요한 항목만 {service} 문서에 직접 옮김")
    if plans and service_key(service)[2]:
        sys.exit(f"PRD·IA가 있는 버전은 PATCH 번호({service})로 재개할 수 없음")
    changed = [text for doc in docs for text in since_canceled(specs, doc, service)]
    renamed = {}
    if plans:
        shutil.copytree(f"updates/{source}", f"updates/{service}")
        for doc in plans:
            path, new = f"updates/{service}/{doc['name']}", Specs().next_id("DOC")
            unmark(path)
            text = open(path, encoding="utf-8").read()
            write(path, re.sub(rf'^(version: "?){re.escape(source)}-', rf"\g<1>{service}-", text.replace(doc["id"], new), count=1, flags=re.M))
            renamed[doc["id"]] = new
            data = read_json(f"updates/{service}/manifest.json")
            for item in data.get("documents", []):
                item["document_id"] = renamed.get(item["document_id"], item["document_id"])
            write_json(f"updates/{service}/manifest.json", {**data, "service_version": service})
            print(f"{doc['name']}: {source}에서 가져옴 (새 문서 ID {new})")
        print(f"확인 필요: updates/{service}의 제목·본문에 남은 {source} 표기")
    for doc in docs:
        made = copy_doc(specs, doc, folder_of(specs, doc["feature"], service))
        if made["path"].endswith(".md"):
            unmark(made["path"])
            if plans:
                write(made["path"], open(made["path"], encoding="utf-8").read().replace(f"updates/{source}/", f"updates/{service}/"))
        rename_versions(made, source, service)
        data = read_json(f"{made['base']}/manifest.json")
        for ref in data.get("planning_refs", []):
            ref["document_id"] = renamed.get(ref["document_id"], ref["document_id"])
        write_json(f"{made['base']}/manifest.json", data)
        print(f"{doc['id']} ({doc['name']}): {source}에서 가져옴. 문서 버전 {doc['version'].replace(source, service)}")
    for fid in specs.features:
        old = manifest_of(folder_of(specs, fid, source), fid)
        if old.get("removed") or old.get("deprecated"):
            print(f"확인 필요: {source}에서 {fid}에 한 삭제·폐기는 가져오지 않음. 필요하면 다시 실행")
    for text in changed:
        print(text)
    print("확인 필요: 문서 버전의 차수를 기획 담당자에게 확인 (open_version.py --version으로 변경)")


def rename_versions(doc, old, new):
    """옮긴 문서의 버전·도입 표기·배지를 새 서비스 버전으로 바꾼다. 수정 차수는 그대로다."""
    base, path = doc["base"], doc["path"]
    number = re.compile(rf"{re.escape(old)}-(\d+)(?!\d)")
    if path.endswith(".md"):
        text = open(path, encoding="utf-8").read()
        text = re.sub(rf'^(version: "?){re.escape(old)}-', rf"\g<1>{new}-", text, count=1, flags=re.M)
        text = re.sub(rf"((?:도입|전면 개편): |`){re.escape(old)}(?=`|\b(?!-))", rf"\g<1>{new}", text)
        write(path, text.replace(f"{old} 기준", f"{new} 기준"))
    elif path.endswith(".json"):
        for name in (path, f"{base}/elements.json"):
            if os.path.exists(name):
                data = read_json(name)
                for key in ("version", "source_version"):
                    if number.fullmatch(data.get(key) or ""):
                        data[key] = data[key].replace(old, new)
                write_json(name, data)
        print(f"확인 필요: {path}에 연결한 Figma 페이지 이름은 {old}로 시작함. 페이지 이름을 {new}로 바꾼 뒤 refresh_figma_nodes.py 실행")
    else:
        data = read_json(f"{base}/manifest.json")
        for item in data["documents"]:
            if item["document_id"] == doc["id"]:
                item["version"] = item["version"].replace(old, new)
        write_json(f"{base}/manifest.json", data)


def drop(specs, did, service):
    usable(specs, service)
    docs = [d for d in specs.contents.get(did, []) if d["service"] == service]
    if not docs:
        sys.exit(f"{service}에서 바꾼 {did} 문서가 없음")
    for doc in group(specs, docs[0], service):
        if not [d for d in specs.contents[doc["id"]] if service_key(d["service"]) < service_key(service) and d["service"] not in specs.canceled]:
            sys.exit(f"{doc['name']}은 {service}에서 처음 만든 문서. 없애려면 remove 사용")
        delete_doc(Specs(), doc)
        back = Specs().resolve(doc["id"], service)
        print(f"{doc['id']}: {service}에서 바꾼 내용을 없애고 " + (f"{back['service']}의 문서({back['version']})를 이어받음" if back else "이어받을 문서 없음"))


def move(specs, did, fid, service):
    usable(specs, service)
    doc = specs.resolve(did, service)
    if not doc or not doc["name"].startswith("policies/"):
        sys.exit(f"{service}의 정책 문서만 옮길 수 있음")
    if doc["feature"] == fid:
        sys.exit(f"이미 {fid}의 문서")
    base = folder_of(specs, fid, service)
    if os.path.exists(f"{base}/{doc['name']}"):
        sys.exit(f"{base}/{doc['name']}에 이미 파일이 있음")
    made = copy_doc(specs, doc, base, fid)
    if doc["service"] == service:
        delete_doc(specs, doc)
    now = Specs()
    for feature in (doc["feature"], fid):
        spec = next((d for i in now.contents if (d := now.resolve(i, service)) and d["feature"] == feature and d["name"] == "spec.md"), None)
        if spec and spec["service"] == service:
            data = read_json(f"{spec['base']}/manifest.json")
            refs = [r for r in data.get("planning_refs", []) if r["document_id"] != did]
            data["planning_refs"] = refs + ([{"document_id": did, "type": "feature-policy"}] if feature == doc["feature"] else [])
            write_json(f"{spec['base']}/manifest.json", data)
    print(f"{did}: {service}부터 담당 기능 {doc['feature']} → {fid} ({made['path']})")


def renumber(specs, old, new, only):
    usable(specs, new)
    if old in specs.canceled or old not in specs.services:
        sys.exit(f"옮길 수 없는 서비스 버전: {old}")
    names = [only] if only else list(specs.features)
    moves = [(folder_of(specs, fid, old), folder_of(specs, fid, new), fid) for fid in names if os.path.isdir(folder_of(specs, fid, old))]
    if not only and os.path.isdir(f"updates/{old}"):
        if service_key(new)[2]:
            sys.exit(f"PRD·IA가 있는 버전은 PATCH 번호({new})로 옮길 수 없음")
        if os.path.isdir(f"updates/{new}"):
            sys.exit(f"updates/{new}가 이미 있음")
    for _, target, fid in moves:
        if os.path.isdir(target):
            sys.exit(f"{target}에 이미 {new}의 변경이 있음. 문서마다 직접 합쳐야 함")
    kept = [d["path"] for docs in specs.contents.values() for d in docs if (d["base"], folder_of(specs, d["feature"], new), d["feature"]) in moves and service_of(d["version"]) != old and service_key(service_of(d["version"])) > service_key(new)]
    if kept:
        sys.exit(f"{new}보다 뒤 버전의 내용을 그대로 둔 문서가 있어 옮길 수 없음 ({', '.join(kept)})")
    between = [s for s in specs.services if min(map(service_key, (old, new))) < service_key(s) < max(map(service_key, (old, new))) and s not in specs.canceled]
    clash = [f"{fid} {s}" for _, _, fid in moves for s in between if os.path.isdir(folder_of(specs, fid, s))]
    if clash:
        print(f"확인 필요: {old}와 {new} 사이에 같은 기능을 바꾼 버전이 있음 ({', '.join(clash)}). 내용이 겹치지 않는지 확인")
    mapping = dict((a, b) for a, b, _ in moves)
    if not only and os.path.isdir(f"updates/{old}"):
        shutil.move(f"updates/{old}", f"updates/{new}")
        mapping[f"updates/{old}"] = f"updates/{new}"
        data = read_json(f"updates/{new}/manifest.json")
        write_json(f"updates/{new}/manifest.json", {**data, "service_version": new})
        for name in ("PRD.md", "IA.md"):
            if os.path.exists(f"updates/{new}/{name}"):
                path = f"updates/{new}/{name}"
                write(path, re.sub(rf'^(version: "?){re.escape(old)}-', rf"\g<1>{new}-", open(path, encoding="utf-8").read(), count=1, flags=re.M))
        print(f"확인 필요: updates/{new}의 제목·본문에 남은 {old} 표기")
    if not mapping:
        sys.exit(f"{old}에서 바꾼 문서가 없음")
    for a, b, _ in moves:
        shutil.move(a, b)
    relocated = lambda p: next((b + p[len(a):] for a, b in mapping.items() if p == a or p.startswith(a + "/")), p)  # noqa: E731
    for top in ("features", "updates"):
        for d, _, files in os.walk(top):
            for name in files:
                if name.endswith(".md"):
                    path = f"{d}/{name}"
                    text = open(path, encoding="utf-8").read()
                    made = LINK.sub(lambda m: m.group(0) if OUTSIDE.match(m.group(1)) or relocated(target_of(path, m.group(1))) == target_of(path, m.group(1)) else f"]({link_to(relocated(target_of(path, m.group(1))), path, m.group(1))})", text)
                    if made != text:
                        write(path, made)
    for docs in Specs().contents.values():
        for doc in docs:
            if doc["base"] in mapping.values() and service_of(doc["version"]) == old:
                rename_versions(doc, old, new)
    print(f"{old} → {new}: {', '.join(fid for _, _, fid in moves)}")


def cancel(specs, service, reason):
    usable(specs, service)
    if service not in Specs(published()).services:
        sys.exit(f"{service}은 main에 없음. 병합 전 기획은 취소가 아니라 작업 브랜치에서 그 버전 폴더를 삭제")
    later = sorted({d["path"] for docs in specs.contents.values() if any(x["service"] == service for x in docs) for d in docs if service_key(d["service"]) > service_key(service) and d["service"] not in specs.canceled})
    done = [f"{f['title']}({fid})" for fid, f in specs.features.items() if os.path.isdir(folder_of(specs, fid, service))]
    data = read_json("registry/canceled.json")
    data["versions"].append({"service_version": service, "reason": reason})
    write_json("registry/canceled.json", data)
    for path in specs.files:
        m = PLACE.fullmatch(path)
        if path.endswith(".md") and (m and m.group(3) == service or path in (f"updates/{service}/PRD.md", f"updates/{service}/IA.md")):
            mark(path, "취소", reason)
    now = Specs()
    for s in now.services:
        if service_key(s) > service_key(service) and s not in now.canceled:
            for did in specs.contents:
                old, new = specs.resolve(did, s), now.resolve(did, s)
                if old and old["service"] == service:
                    print(f"확인 필요: {s}이 이어받던 {specs.features[old['feature']]['title']} {old['name']}({old['version']})이 " + (f"{new['version']} 내용으로 돌아감" if new else "없어짐") + f". {s}에 남기려면 restore {did} {s} --from {service} 실행")
    for path in later:
        print(f"확인 필요: {path}은 {service} 뒤에 만든 문서. 취소한 내용이 들어 있으면 뺄지 기획 담당자에게 확인")
    for path in Specs().files:
        if PLACE.fullmatch(path) and PLACE.fullmatch(path).group(3) != service and path.endswith(".md") and f"updates/{service}/" in open(path, encoding="utf-8").read():
            print(f"확인 필요: {path}에 취소한 {service} PRD·IA 연결이 남아 있음")
    print(f"{service} 취소: {', '.join(done) or '바꾼 기능 없음'}. 문서는 그대로 남고 다른 버전이 이어받지 않음 (versions/{service}.md)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="work", required=True)
    for name, fields in (("remove", ("document", "service")), ("deprecate", ("feature", "service")), ("move", ("document", "feature", "service")), ("restore", ("item", "service")),
                         ("drop", ("document", "service")), ("renumber", ("old", "new")), ("cancel", ("service",))):
        p = sub.add_parser(name)
        for field in fields:
            p.add_argument(field)
        if name in ("deprecate", "cancel"):
            p.add_argument("--reason", required=True)
        if name == "deprecate":
            p.add_argument("--replaced-by", dest="replaced")
        if name == "restore":
            p.add_argument("--from", dest="source")
        if name == "renumber":
            p.add_argument("--only")
    args, specs = parser.parse_args(), Specs()
    for field, pool in (("document", specs.contents), ("feature", specs.features), ("only", specs.features), ("replaced", specs.features), ("item", {*specs.contents, *specs.features, "all"})):
        if getattr(args, field, None) and getattr(args, field) not in pool:
            sys.exit(f"레포에 없는 ID: {getattr(args, field)}")
    before, broken = {s: dead_links(specs, s) for s in specs.services}, broken_links()
    if args.work == "remove":
        remove(specs, args.document, args.service)
    elif args.work == "deprecate":
        deprecate(specs, args.feature, args.service, args.reason, args.replaced)
    elif args.work == "move":
        move(specs, args.document, args.feature, args.service)
    elif args.work == "restore":
        restore(specs, args.item, args.service, args.source)
    elif args.work == "drop":
        drop(specs, args.document, args.service)
    elif args.work == "renumber":
        renumber(specs, args.old, args.new, args.only)
    else:
        cancel(specs, args.service, args.reason)
    finish()
    now = Specs()
    for s in now.services:
        for path, target in sorted(dead_links(now, s) - before.get(s, set())) if s not in now.canceled and s in before else []:
            print(f"확인 필요: {s}에서 {path}이 없어진 문서({target})로 연결됨. {s}에서 이 링크를 빼려면 open_version.py로 {s}의 문서를 열어 수정, 그대로 두면 versions/{s}.md의 「링크 주의」에 표시")
    for path, target in sorted(broken_links() - broken):
        print(f"확인 필요: {path}에 없는 파일({target})로 가는 링크가 남아 있음. 링크를 빼거나 다른 문서로 연결해야 검사를 통과함")


if __name__ == "__main__":
    with all_or_nothing():
        run(main)
