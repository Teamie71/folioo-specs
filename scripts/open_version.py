#!/usr/bin/env python3
"""서비스 버전의 문서가 어디에 있는지 찾고, 기획 담당자가 정한 대로 고칠 준비를 한다.

보기:             python3 scripts/open_version.py v3.1.0 FEAT-003
고칠 문서 지정:   python3 scripts/open_version.py v3.1.0 FEAT-003 spec.md
새 문서 버전:     python3 scripts/open_version.py v3.2.0 FEAT-003 spec.md --version v3.2.0-1 [--new]
그 버전만 수정:   python3 scripts/open_version.py v3.1.0 FEAT-003 spec.md --only [--version v3.1.0-1]

문서는 버전 폴더 안의 이름(spec.md, policies/rule.md) 또는 문서 ID로 지정한다. 화면 설명과 와이어프레임은 항상 함께 다룬다.
그 서비스 버전에 문서가 없으면(앞 버전에서 이어받으면) 선택지만 출력하고 아무것도 바꾸지 않는다.
--version을 쓰면 앞 버전의 문서를 그대로 두고 그 서비스 버전의 문서를 새로 만든다. 등록되지 않은 서비스 버전이면 --new도 필요하다.
앞 버전의 문서를 이미 고쳐 아직 병합하지 않았으면 --carry(고친 내용을 새 문서로 옮김) 또는 --inherit(앞 버전에도 남김)를 정해야 한다.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from doc_files import all_or_nothing, copy_doc, delete_doc, finish, is_new, published, set_version, unpublished  # noqa: E402
from versioning import SCREEN, Specs, document_key, git, run, service_key, service_of  # noqa: E402


def line(specs, doc):
    share = ", ".join(specs.sharing(doc)) or "없음"
    later = ", ".join(f"{d['service']}({d['version']})" for d in specs.later(doc))
    return f"{doc['id']}\t{doc['version']}\t{doc['path']}\t이 문서를 쓰는 버전: {share}" + (f"\t따로 있는 뒤 버전: {later}" if later else "")


def put_back(specs, doc, files, rev):
    """앞 버전의 문서를 main에 반영된 내용으로 되돌린다. main에 없던 문서면 지운다."""
    if is_new(doc, rev):
        delete_doc(specs, doc)
        return
    for name in files:
        if git("ls-tree", "--name-only", rev, name).strip():
            git("checkout", rev, "--", name)
            git("reset", "-q", "--", name)
        elif os.path.exists(name):
            os.remove(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("service")
    parser.add_argument("feature")
    parser.add_argument("documents", nargs="*")
    parser.add_argument("--version")
    for name in ("only", "new", "carry", "inherit"):
        parser.add_argument(f"--{name}", action="store_true")
    args = parser.parse_args()
    service, fid, specs = args.service, args.feature, Specs()
    if not service_key(service) or fid not in specs.features:
        sys.exit("사용: python3 scripts/open_version.py <서비스 버전> <FEAT-ID> [문서…] [--version 문서버전] [--only] [--new]")
    if service in specs.canceled:
        sys.exit(f"{service}은 취소된 서비스 버전 ({specs.canceled[service]['reason']}). 다시 진행하려면 기획 담당자가 정한 새 번호 사용")
    if service not in specs.services and not args.new:
        sys.exit(f"등록되지 않은 서비스 버전: {service}. 기획 담당자가 정한 새 버전이면 --new 사용 (등록된 버전: {', '.join(specs.services)})")
    if args.version and (not document_key(args.version) or service_of(args.version) != service):
        sys.exit(f"--version은 {service}-<수정 차수> 형식")
    if (args.version or args.only) and not args.documents:
        sys.exit("고칠 문서를 지정 (예: spec.md). 고치지 않을 문서는 열지 않음")
    found = [doc for did in specs.contents if (doc := specs.resolve(did, service)) and doc["feature"] == fid]
    if not found:
        gone = specs.deprecation(fid, service)
        if gone:
            sys.exit(f"{service}에는 {specs.features[fid]['title']}({fid}) 기획이 없음. {gone['service']}에서 폐기 ({gone['path']})")
        places = sorted({d["service"] for docs in specs.contents.values() for d in docs if d["feature"] == fid}, key=service_key)
        sys.exit(f"{service}에는 {specs.features[fid]['title']}({fid}) 기획이 없음" + (f". {places[0]}부터 있음. {service}부터 있게 하려면 manage_docs.py renumber 사용" if places else ""))
    chosen = []
    for name in args.documents:
        picked = [d for d in found if name.rstrip("/") in (d["id"], d["name"].rstrip("/"))]
        if not picked:
            sys.exit(f"{service}의 {fid}에 {name} 문서가 없음. 있는 문서: {', '.join(d['name'] for d in found)}")
        chosen += [d for d in found if d in picked or (picked[0]["name"] in SCREEN and d["name"] in SCREEN)]
    chosen = [d for i, d in enumerate(chosen) if d not in chosen[:i]]
    if not chosen:
        print("\n".join(line(specs, d) for d in found))
        return

    inherited = [d for d in chosen if d["service"] != service]
    for doc in chosen:
        if args.version and document_key(doc["version"]) and document_key(args.version) < document_key(doc["version"]):
            sys.exit(f"{doc['name']}: {args.version}이 현재 {doc['version']}보다 앞 번호")
    if inherited and not args.version:
        print(f"{service}은 아래 문서를 앞 버전에서 이어받음. 어느 버전부터 바꿀지 기획 담당자에게 확인 (아직 바꾼 것 없음)")
        for doc in inherited:
            print(f"  {doc['path']} ({doc['version']}). 이 문서를 쓰는 버전: {', '.join(specs.sharing(doc))}")
        print(f"  1) 이 문서를 쓰는 버전 모두 변경 → {' / '.join(sorted({d['service'] for d in inherited}, key=service_key))}의 문서를 고침")
        print(f"  2) {service}부터 변경 → --version {service}-<기획 담당자가 정한 차수>")
        print(f"  3) {service}만 변경 → --only --version {service}-<기획 담당자가 정한 차수>")
        sys.exit(2)
    base = published()
    edited = {d["id"]: unpublished(specs, d, base) for d in chosen}
    if any(edited[d["id"]] for d in inherited) and not (args.carry or args.inherit):
        print("앞 버전의 문서에 아직 병합하지 않은 내용이 있음. 그 내용을 어디에 둘지 기획 담당자에게 확인 (아직 바꾼 것 없음)")
        for doc in inherited:
            for name in edited[doc["id"]]:
                print(f"  {name}")
        print(f"  1) {service}에만 반영하고 앞 버전은 되돌림 → --carry")
        print("  2) 앞 버전에도 남김 → --inherit")
        sys.exit(2)

    for doc in chosen:
        if args.only:
            # 이 문서를 이어받던 바로 뒤 버전에 지금까지의 내용을 남김
            after = [s for s in specs.sharing(doc) if service_key(s) > service_key(service)]
            if after and is_new(doc, base):
                sys.exit(f"{doc['path']}는 아직 main에 없는 문서라 따로 남길 기존 내용이 없음. {after[0]}의 문서를 직접 만들어 구분")
            if after:
                copy_doc(specs, doc, f"features/{doc['base'].split('/')[1]}/{after[0]}", rev=base if edited[doc["id"]] else None)
                print(f"{after[0]}에 기존 내용({doc['version']})을 따로 남김. 앞으로 {doc['service']}의 수정은 {after[0]}부터 자동으로 이어지지 않음")
            else:
                print(f"{service} 뒤에 이 문서를 이어받는 버전이 없음. 나중에 만드는 버전은 이번 수정을 이어받으므로, 그때 필요하면 그 버전의 문서를 따로 고침")
        if doc in inherited:
            made = copy_doc(specs, doc, f"features/{doc['base'].split('/')[1]}/{service}")
            if edited[doc["id"]] and not args.inherit:
                put_back(specs, doc, edited[doc["id"]], base)
                print(f"{doc['path']}: 고치던 내용을 {service}로 옮기고 이전 내용으로 되돌림")
            doc = made
        if args.version:
            set_version(doc, args.version)
    if args.version or args.only:
        finish()
        specs = Specs()
    for doc in chosen:
        print(line(specs, specs.resolve(doc["id"], service)))


if __name__ == "__main__":
    with all_or_nothing():
        run(main)
