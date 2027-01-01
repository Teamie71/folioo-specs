"""버전 조회·수정·삭제·폐기·취소와 PR 검사를 작은 가상 레포에서 확인한다. 실행: python3 -m unittest discover -s tests"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
A, B = "features/FEAT-001-alpha", "features/FEAT-002-beta"
ROOT_DOCS = {A: ("알파", "DOC-001", "DOC-002", "DOC-003", "DOC-004"), B: ("베타", "DOC-005", "DOC-006", "DOC-007", "DOC-008")}


class VersionTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(SCRIPTS, f"{self.root}/scripts", ignore=shutil.ignore_patterns("__pycache__"))
        self.number = 1
        self.sh("git", "init", "-q", "-b", "main")
        self.sh("git", "config", "user.name", "t")
        self.sh("git", "config", "user.email", "t@t")
        for n, (base, (name, spec, rule, screen, frame)) in enumerate(ROOT_DOCS.items()):
            policy = "rule.md" if base == A else "beta-rule.md"
            self.make_feature(base, f"FEAT-00{n + 1}", name, "v1.0.0", spec, rule, screen, frame, policy, f"SCR-00{n + 1}")
        self.write(f"{A}/v1.0.0/assets/data/list.csv", "가,나")
        self.change_json(f"{A}/v1.0.0/manifest.json", lambda d: d["documents"].append({"document_id": "DOC-019", "type": "reference-data", "path": "assets/data/", "version": "v1.0.0-1"}))
        self.write("updates/v1.0.0/PRD.md", '---\ndocument_id: DOC-020\ndocument_type: prd\nversion: "v1.0.0-1"\n---\n\n# v1.0.0 PRD\n')
        self.write("updates/v1.0.0/manifest.json", json.dumps({"service_version": "v1.0.0", "documents": []}))
        self.write("registry/features.json", json.dumps({"features": [{"feature_id": f"FEAT-00{n + 1}", "title": v[0], "path": f"{b}/"} for n, (b, v) in enumerate(ROOT_DOCS.items())]}))
        self.write("registry/canceled.json", json.dumps({"versions": []}))
        self.py("build_versions")
        self.commit("시작")
        self.main_ref()

    def make_feature(self, base, fid, name, service, spec, rule, screen, frame, policy, scr):
        folder, version = f"{base}/{service}", f"{service}-1"
        front = '---\ndocument_id: {}\ndocument_type: {}\nfeature_id: ' + fid + f'\nversion: "{version}"\n---\n\n'
        self.write(f"{folder}/spec.md", front.format(spec, "feature-spec") + f"# {name}\n\n- 도입: {service}\n- [정책](policies/{policy})\n- [화면](screen-description.md)\n- [PRD](../../../updates/v1.0.0/PRD.md)\n\n- 처음 내용\n")
        self.write(f"{folder}/policies/{policy}", front.format(rule, "feature-policy") + f"# {name} 정책\n\n- 도입: {service}\n- [명세](../spec.md)\n\n- 최대 50자\n")
        self.write(f"{folder}/screen-description.md", front.format(screen, "screen-description") + f"# {name} 화면\n\n- [명세](spec.md)\n\n## {scr} · {name}\n\n")
        self.write(f"{folder}/wireframe.json", json.dumps({"document_id": frame, "feature_id": fid, "version": version, "figma": {"file_key": "K1", "file_name": "옛 파일", "page": {"node_id": "10:1", "name": version, "url": "https://www.figma.com/design/K1/?node-id=10-1"}}, "screens": [{"screen_id": scr, "frame_node_id": "10:2", "image_path": "assets/wireframes/a.txt"}]}))
        self.write(f"{folder}/elements.json", json.dumps({"elements": []}))
        self.write(f"{folder}/assets/wireframes/a.txt", "그림1")
        self.write(f"{folder}/manifest.json", json.dumps({"feature_id": fid, "planning_refs": [], "documents": [
            {"document_id": spec, "type": "feature-spec", "path": "spec.md"}, {"document_id": rule, "type": "feature-policy", "path": f"policies/{policy}"},
            {"document_id": screen, "type": "screen-description", "path": "screen-description.md"}, {"document_id": frame, "type": "wireframe", "path": "wireframe.json"}], "assets": []}))

    # 도구
    def sh(self, *args, ok=True):
        out = subprocess.run(args, cwd=self.root, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "BASE_SHA": "", "HEAD_SHA": "", "HEAD_REF": "", "GITHUB_ACTIONS": ""})
        if ok and out.returncode:
            self.fail(f"{args}\n{out.stdout}{out.stderr}")
        return out.stdout + out.stderr

    def py(self, name, *args, ok=True):
        return self.sh(sys.executable, f"scripts/{name}.py", *args, ok=ok)

    def main_ref(self):
        self.sh("git", "update-ref", "refs/remotes/origin/main", "main")

    def path(self, name):
        return os.path.join(self.root, name)

    def read(self, name):
        with open(self.path(name), encoding="utf-8") as f:
            return f.read()

    def write(self, name, text):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), "w", encoding="utf-8") as f:
            f.write(text)

    def change_json(self, name, change):
        data = json.loads(self.read(name))
        change(data)
        self.write(name, json.dumps(data))

    def add(self, name, line):
        self.write(name, self.read(name) + f"- {line}\n")

    def commit(self, title="✏️ change: 수정"):
        self.sh("git", "add", "-A")
        self.sh("git", "commit", "-qm", title, "--allow-empty")

    def branch(self, name="planning/x"):
        self.sh("git", "checkout", "-qb", name, "main")

    def join(self, name):
        """작업 브랜치를 main에 병합"""
        self.sh("git", "checkout", "-q", "main")
        self.sh("git", "merge", "-q", "--no-ff", name, "-m", f"Merge pull request #1 from a/{name}")
        out = self.py("check_commits", "--merged", ok=False)
        self.main_ref()
        return out

    def merge(self, *works, title="✏️ change: 수정"):
        self.number += 1
        self.branch(f"planning/w{self.number}")
        for work in works:
            work()
        self.py("build_versions")
        self.commit(title)
        self.join(f"planning/w{self.number}")

    def start(self, version, base=A, name="spec.md", line=None):
        """문서를 새 버전으로 만들고 한 줄 추가"""
        service, fid = version.rsplit("-", 1)[0], base.split("/")[1][:8]
        self.py("open_version", service, fid, name, "--version", version, "--new")
        path = f"{base}/{service}/{name}"
        if name.endswith(".md"):
            self.add(path, line or f"{version} 내용")
        if name == "screen-description.md":
            self.change_json(f"{base}/{service}/wireframe.json", lambda d: d["figma"]["page"].update(name=version))
        return path

    def docs(self, *args):
        return self.py("manage_docs", *args)

    def show(self, service, did):
        for row in self.py("build_versions", "--show", service).splitlines():
            cells = row.split("\t")
            if len(cells) == 4 and cells[1] == did:
                if cells[3].endswith("/"):
                    return cells[2], "".join(self.read(f"{cells[3]}{n}") for n in sorted(os.listdir(self.path(cells[3]))))
                return cells[2], self.read(cells[3])
        return None

    def assertClean(self):
        out = [x for x in self.py("check_specs", ok=False).splitlines() if x.startswith(("오류", "Traceback", "경고"))]
        self.assertEqual([e for e in out if "assets[]" not in e], [])

    def assertHas(self, service, did, text):
        found = self.show(service, did)
        self.assertIsNotNone(found, f"{service}에 {did} 없음")
        self.assertIn(text, found[1])

    def assertHasNot(self, service, did, text):
        self.assertNotIn(text, self.show(service, did)[1])

    def test_start(self):
        self.assertClean()

    # 이어받기와 수정
    def test_new_version_leaves_old_files_alone(self):
        before = {n: self.read(f"{A}/v1.0.0/{n}") for n in ("spec.md", "screen-description.md", "manifest.json", "policies/rule.md")}
        self.merge(lambda: self.start("v2.0.0-1"), lambda: self.start("v2.0.0-1", name="policies/rule.md"))
        for name, text in before.items():
            self.assertEqual(self.read(f"{A}/v1.0.0/{name}"), text)
        self.assertEqual(sorted(os.listdir(self.path(f"{A}/v2.0.0"))), ["manifest.json", "policies", "spec.md"])
        self.assertIn("](../v1.0.0/screen-description.md)", self.read(f"{A}/v2.0.0/spec.md"))
        self.assertIn("](policies/rule.md)", self.read(f"{A}/v2.0.0/spec.md"))
        self.assertClean()

    def test_old_fix_reaches_following_versions_only(self):
        self.merge(lambda: self.start("v1.1.0-1"))
        self.merge(lambda: self.start("v2.0.0-1"))
        self.merge(lambda: self.start("v1.1.1-1", B))
        self.merge(lambda: self.add(f"{A}/v1.1.0/spec.md", "중요 수정"))
        for service in ("v1.1.0", "v1.1.1"):
            self.assertHas(service, "DOC-001", "중요 수정")
        for service in ("v1.0.0", "v2.0.0"):
            self.assertHasNot(service, "DOC-001", "중요 수정")
        self.assertClean()

    def test_changing_spec_keeps_screen_inherited(self):
        self.merge(lambda: self.start("v1.1.0-1"))
        self.merge(lambda: self.add(f"{A}/v1.0.0/screen-description.md", "화면 중요 수정"))
        self.assertHas("v1.1.0", "DOC-003", "화면 중요 수정")

    def test_middle_and_parallel_versions(self):
        for version in ("v2.0.0-1", "v1.2.0-1", "v1.1.0-1"):
            self.merge(lambda: self.start(version))
        for service in ("v1.1.0", "v1.2.0", "v2.0.0"):
            self.assertHas(service, "DOC-001", f"{service}-1 내용")
        self.assertHasNot("v1.2.0", "DOC-001", "v1.1.0-1 내용")
        self.assertClean()

    def test_inherited_document_asks_before_changing(self):
        self.merge(lambda: self.start("v1.1.0-1", B))
        self.assertIn("기획 담당자에게 확인", self.py("open_version", "v1.1.0", "FEAT-001", "spec.md", ok=False))
        self.assertEqual(self.sh("git", "status", "--porcelain"), "")
        self.assertIn("등록되지 않은", self.py("open_version", "v9.9.9", "FEAT-001", ok=False))

    def test_other_versions_are_shown(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.assertIn("따로 있는 뒤 버전: v2.0.0(v2.0.0-1)", self.py("open_version", "v1.0.0", "FEAT-001", "spec.md"))

    def test_version_decided_after_editing(self):
        """먼저 고친 뒤 새 버전으로 정하면 앞 버전에는 남지 않음"""
        self.branch()
        self.add(f"{A}/v1.0.0/spec.md", "나중에 정함")
        out = self.py("open_version", "v1.1.0", "FEAT-001", "spec.md", "--version", "v1.1.0-1", "--new", ok=False)
        self.assertIn("--carry", out)
        self.assertFalse(os.path.exists(self.path(f"{A}/v1.1.0")))
        self.py("open_version", "v1.1.0", "FEAT-001", "spec.md", "--version", "v1.1.0-1", "--new", "--carry")
        self.assertHas("v1.1.0", "DOC-001", "나중에 정함")
        self.assertHasNot("v1.0.0", "DOC-001", "나중에 정함")
        self.assertClean()

    def test_version_decided_after_commit_and_for_images(self):
        self.branch()
        self.write(f"{A}/v1.0.0/assets/wireframes/a.txt", "그림2")
        self.write(f"{A}/v1.0.0/assets/wireframes/b.txt", "새 그림")
        self.commit()
        self.py("open_version", "v1.1.0", "FEAT-001", "wireframe.json", "--version", "v1.1.0-1", "--new", "--carry")
        self.assertEqual(self.read(f"{A}/v1.0.0/assets/wireframes/a.txt"), "그림1")
        self.assertFalse(os.path.exists(self.path(f"{A}/v1.0.0/assets/wireframes/b.txt")))
        self.assertEqual(self.read(f"{A}/v1.1.0/assets/wireframes/b.txt"), "새 그림")

    def test_only_this_version(self):
        self.merge(lambda: self.start("v1.2.0-1", B))
        self.merge(lambda: (self.py("open_version", "v1.0.0", "FEAT-001", "spec.md", "--only"), self.add(f"{A}/v1.0.0/spec.md", "여기만")))
        self.assertHas("v1.0.0", "DOC-001", "여기만")
        self.assertHasNot("v1.2.0", "DOC-001", "여기만")
        self.assertEqual(self.show("v1.2.0", "DOC-001")[0], "v1.0.0-1")
        self.merge(lambda: (self.py("open_version", "v1.1.0", "FEAT-001", "assets/data/", "--only", "--version", "v1.1.0-1", "--new"), self.write(f"{A}/v1.1.0/assets/data/list.csv", "다")))
        self.assertEqual([self.show(s, "DOC-019")[1] for s in ("v1.0.0", "v1.1.0", "v1.2.0")], ["가,나", "다", "가,나"])
        self.assertClean()

    def test_only_after_editing(self):
        self.merge(lambda: self.start("v1.2.0-1", B))
        self.branch()
        self.add(f"{A}/v1.0.0/spec.md", "여기만")
        self.py("open_version", "v1.0.0", "FEAT-001", "spec.md", "--only")
        self.assertHas("v1.0.0", "DOC-001", "여기만")
        self.assertHasNot("v1.2.0", "DOC-001", "여기만")

    # 목록과 링크
    def test_page_explains_links(self):
        self.merge(lambda: self.start("v2.0.0-1", name="policies/rule.md"))
        page = self.read("versions/v2.0.0.md")
        self.assertIn(f"{A}/v2.0.0/policies/rule.md", page.split("링크 주의")[1])
        self.assertNotIn("링크 주의", self.read("versions/v1.0.0.md"))
        self.assertIn("**[정책: 알파 정책]", page)

    def test_outdated_page_is_rejected(self):
        self.write(f"{A}/v1.0.0/spec.md", self.read(f"{A}/v1.0.0/spec.md").replace("v1.0.0-1", "v1.0.0-2"))
        self.assertIn("build_versions.py 실행", self.py("check_specs", ok=False))

    def test_lookup_works_without_history(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        shutil.rmtree(self.path(".git"))
        self.assertHas("v1.0.0", "DOC-001", "처음 내용")

    # 이동·삭제·폐기·복원
    def test_move_policy(self):
        self.merge(lambda: self.start("v2.0.0-1"), lambda: self.docs("move", "DOC-002", "FEAT-002", "v2.0.0"))
        self.assertHas("v1.0.0", "DOC-002", "최대 50자")
        self.assertTrue(os.path.exists(self.path(f"{A}/v1.0.0/policies/rule.md")))
        self.assertIn("../../FEAT-002-beta/v2.0.0/policies/rule.md", self.read(f"{A}/v2.0.0/spec.md"))
        self.assertClean()
        self.cancel("v2.0.0")
        self.merge(lambda: self.start("v2.1.0-1", B))
        self.assertHas("v2.1.0", "DOC-002", "최대 50자")
        self.assertClean()

    def test_remove_and_undo(self):
        self.merge(lambda: self.docs("remove", "DOC-002", "v2.0.0"))
        self.assertIsNone(self.show("v2.0.0", "DOC-002"))
        self.assertHas("v1.0.0", "DOC-002", "최대 50자")
        self.assertIn("이 버전에 없음", self.read("versions/v2.0.0.md"))
        self.assertClean()
        self.merge(lambda: self.docs("restore", "DOC-002", "v3.0.0"))
        self.assertIsNone(self.show("v2.0.0", "DOC-002"))
        self.assertHas("v3.0.0", "DOC-002", "최대 50자")
        self.assertClean()
        self.merge(lambda: self.docs("restore", "DOC-002", "v2.0.0"))
        self.assertFalse(os.path.exists(self.path(f"{A}/v2.0.0")))
        self.assertClean()

    def test_remove_in_first_version(self):
        self.merge(lambda: self.docs("remove", "DOC-002", "v1.0.0"), lambda: self.write(f"{A}/v1.0.0/spec.md", self.read(f"{A}/v1.0.0/spec.md").replace("- [정책](policies/rule.md)\n", "")))
        self.assertIsNone(self.show("v1.0.0", "DOC-002"))
        self.assertClean()

    def test_remove_twice_in_reverse_order(self):
        self.merge(lambda: self.docs("remove", "DOC-002", "v3.0.0"))
        self.merge(lambda: self.docs("remove", "DOC-002", "v2.0.0"))
        self.assertHas("v1.0.0", "DOC-002", "최대 50자")
        self.assertClean()

    def test_removal_keeps_later_rewrite(self):
        self.merge(lambda: self.start("v2.0.0-1", name="policies/rule.md"))
        self.merge(lambda: self.docs("remove", "DOC-002", "v1.2.0"))
        self.assertIsNone(self.show("v1.2.0", "DOC-002"))
        self.assertHas("v2.0.0", "DOC-002", "v2.0.0-1 내용")
        self.assertClean()

    def test_deprecate_undo_and_restore(self):
        before = self.read(f"{A}/v1.0.0/spec.md")
        self.merge(lambda: self.docs("deprecate", "FEAT-001", "v2.0.0", "--reason", "중단"))
        self.assertIsNone(self.show("v2.0.0", "DOC-001"))
        self.assertEqual(self.read(f"{A}/v1.0.0/spec.md"), before)
        self.assertIn("없어진 기능", self.read("versions/v2.0.0.md"))
        self.assertIn("폐기", self.py("open_version", "v2.0.0", "FEAT-001", ok=False))
        self.assertClean()
        self.merge(lambda: self.docs("restore", "FEAT-001", "v3.0.0"))
        self.assertIsNone(self.show("v2.0.0", "DOC-001"))
        self.assertHas("v3.0.0", "DOC-001", "처음 내용")
        self.assertClean()
        self.merge(lambda: self.start("v2.0.0-1", B))
        self.merge(lambda: self.docs("restore", "FEAT-001", "v2.0.0"))
        self.assertHas("v2.0.0", "DOC-001", "처음 내용")
        self.assertClean()

    def test_deprecate_between_versions(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.assertIsNotNone(self.show("v2.0.0", "DOC-002"))
        self.merge(lambda: self.docs("deprecate", "FEAT-001", "v1.2.0", "--reason", "중단"))
        self.assertHas("v2.0.0", "DOC-001", "v2.0.0-1 내용")
        self.assertIsNone(self.show("v2.0.0", "DOC-002"))
        self.merge(lambda: self.docs("restore", "FEAT-001", "v2.0.0"))
        self.assertHas("v2.0.0", "DOC-002", "최대 50자")
        self.assertIsNone(self.show("v1.2.0", "DOC-002"))
        self.assertClean()

    def test_drop_change(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.merge(lambda: self.docs("drop", "DOC-001", "v2.0.0"))
        self.assertHasNot("v1.0.0", "DOC-001", "v2.0.0-1")
        self.assertFalse(os.path.exists(self.path(f"{A}/v2.0.0")))
        self.assertClean()

    # 새 기능, 당기기
    def new_feature(self):
        self.make_feature("features/FEAT-003-gamma", "FEAT-003", "감마", "v2.0.0", "DOC-031", "DOC-032", "DOC-033", "DOC-034", "new.md", "SCR-003")
        self.change_json("registry/features.json", lambda d: d["features"].append({"feature_id": "FEAT-003", "title": "감마", "path": "features/FEAT-003-gamma/"}))

    def test_new_feature_moves_to_earlier_version(self):
        self.merge(self.new_feature, lambda: self.start("v2.0.0-1"))
        self.assertIn("renumber", self.py("open_version", "v1.2.0", "FEAT-003", "--new", ok=False))
        self.merge(lambda: self.docs("renumber", "v2.0.0", "v1.2.0", "--only", "FEAT-003"), lambda: self.change_json("features/FEAT-003-gamma/v1.2.0/wireframe.json", lambda d: d["figma"]["page"].update(name="v1.2.0-1")))
        self.assertEqual(self.show("v1.2.0", "DOC-031")[0], "v1.2.0-1")
        self.assertHas("v2.0.0", "DOC-031", "도입: v1.2.0")
        self.assertHasNot("v1.2.0", "DOC-001", "v2.0.0-1 내용")
        self.assertClean()

    def test_whole_version_is_renumbered(self):
        def work():
            self.start("v2.0.0-2", line="`v2.0.0` 새 항목")
            self.write("updates/v2.0.0/PRD.md", '---\ndocument_id: DOC-021\ndocument_type: prd\nversion: "v2.0.0-1"\n---\n\n# PRD\n')
            self.write("updates/v2.0.0/manifest.json", json.dumps({"service_version": "v2.0.0", "documents": []}))
            self.add(f"{A}/v2.0.0/spec.md", "[PRD](../../../updates/v2.0.0/PRD.md)")
        self.merge(work)
        self.merge(lambda: self.docs("renumber", "v2.0.0", "v1.3.0"))
        self.assertHas("v1.3.0", "DOC-001", "`v1.3.0` 새 항목")
        self.assertEqual(self.show("v1.3.0", "DOC-001")[0], "v1.3.0-2")
        self.assertHas("v1.3.0", "DOC-001", "updates/v1.3.0/PRD.md")
        self.assertFalse(os.path.exists(self.path("versions/v2.0.0.md")))
        self.assertClean()

    # 취소
    def others(self, *services):
        """지정한 버전 폴더를 뺀 모든 기획 파일"""
        return [x for x in self.sh("git", "ls-tree", "-r", "HEAD", "features").splitlines() if not any(f"/{s}/" in x for s in services)]

    def cancel(self, service):
        self.out = ""

        def work():
            self.out = self.docs("cancel", service, "--reason", "중단")
        self.merge(work)

    def test_cancel(self):
        before = self.others("v2.0.0")
        self.merge(lambda: self.start("v2.0.0-1"), lambda: self.start("v2.0.0-1", name="screen-description.md"), self.new_feature, lambda: self.docs("deprecate", "FEAT-002", "v2.0.0", "--reason", "x"), lambda: self.docs("remove", "DOC-002", "v2.0.0"))
        self.cancel("v2.0.0")
        self.assertEqual(self.others("v2.0.0"), before)
        self.assertHas("v2.0.0", "DOC-001", "> **취소** · 중단")
        self.assertEqual(self.show("v2.0.0", "DOC-001")[0], "v2.0.0-1")
        self.assertIn("취소된 서비스 버전", self.py("open_version", "v2.0.0", "FEAT-001", ok=False))
        self.assertIn("취소 · 중단", self.read("versions/README.md"))
        self.assertClean()
        self.merge(lambda: self.docs("restore", "FEAT-003", "v2.1.0", "--from", "v2.0.0"), lambda: self.change_json("features/FEAT-003-gamma/v2.1.0/wireframe.json", lambda d: d["figma"]["page"].update(name="v2.1.0-1")))
        self.assertEqual(self.show("v2.1.0", "DOC-031")[0], "v2.1.0-1")
        self.assertHasNot("v2.1.0", "DOC-031", "취소")
        self.assertHas("v2.1.0", "DOC-005", "처음 내용")
        self.assertClean()

    def test_cancel_keeps_later_version(self):
        self.merge(lambda: self.start("v2.0.0-1", line="`v2.0.0` 취소될 항목"))
        self.merge(lambda: self.start("v3.0.0-1"))
        self.cancel("v2.0.0")
        self.assertIn("취소한 내용이 들어 있으면", self.out)
        self.assertEqual(self.show("v3.0.0", "DOC-001")[0], "v3.0.0-1")
        self.assertIn("취소한 서비스 버전 v2.0.0 표기", self.py("check_specs", ok=False))
        self.merge(lambda: self.start("v2.1.0-1", B))
        self.assertEqual(self.show("v2.1.0", "DOC-001")[0], "v1.0.0-1")

    def test_cancel_after_later_deprecation(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.merge(lambda: self.docs("deprecate", "FEAT-001", "v3.0.0", "--reason", "x"))
        self.cancel("v2.0.0")
        self.assertIsNone(self.show("v3.0.0", "DOC-001"))
        self.assertHas("v1.0.0", "DOC-001", "처음 내용")
        self.assertClean()

    def test_consecutive_cancels(self):
        before = self.others("v2.0.0", "v3.0.0")
        for version in ("v2.0.0-1", "v3.0.0-1"):
            self.merge(lambda: self.start(version))
        self.cancel("v2.0.0")
        self.cancel("v3.0.0")
        self.assertEqual(self.others("v2.0.0", "v3.0.0"), before)
        self.merge(lambda: self.start("v3.1.0-1", B))
        self.assertEqual(self.show("v3.1.0", "DOC-001")[0], "v1.0.0-1")

    def test_resume_whole_version(self):
        def work():
            self.start("v2.0.0-2")
            self.write("updates/v2.0.0/PRD.md", '---\ndocument_id: DOC-021\ndocument_type: prd\nversion: "v2.0.0-1"\n---\n\n# PRD\n\n범위\n')
            self.write("updates/v2.0.0/manifest.json", json.dumps({"service_version": "v2.0.0", "documents": [{"document_id": "DOC-021"}]}))
            self.add(f"{A}/v2.0.0/spec.md", "[PRD](../../../updates/v2.0.0/PRD.md)")
            self.change_json(f"{A}/v2.0.0/manifest.json", lambda d: d["planning_refs"].append({"document_id": "DOC-021", "type": "prd"}))
        self.merge(work)
        self.cancel("v2.0.0")
        self.assertIn("> **취소** · 중단", self.read("updates/v2.0.0/PRD.md"))
        self.merge(lambda: self.docs("restore", "all", "v2.1.0", "--from", "v2.0.0"))
        self.assertEqual(self.show("v2.1.0", "DOC-001")[0], "v2.1.0-2")
        self.assertHas("v2.1.0", "DOC-001", "updates/v2.1.0/PRD.md")
        self.assertHas("v2.1.0", "DOC-022", "범위")
        self.assertIn("DOC-022", self.read(f"{A}/v2.1.0/manifest.json"))
        self.assertClean()
        self.assertIn("덮어쓰지 않음", self.py("manage_docs", "restore", "all", "v2.1.0", "--from", "v2.0.0", ok=False))

    def test_same_new_id_from_two_branches(self):
        for name in ("one", "two"):
            self.branch(f"planning/{name}")
            self.assertIn("DOC-021", self.py("build_versions", "--next-ids"))
            self.write(f"{A}/v1.0.0/policies/{name}.md", f'---\ndocument_id: DOC-021\ndocument_type: feature-policy\nfeature_id: FEAT-001\nversion: "v1.0.0-1"\n---\n\n# {name}\n\n- 도입: v1.0.0\n')
            if name == "one":
                self.change_json(f"{A}/v1.0.0/manifest.json", lambda d: d["documents"].insert(0, {"document_id": "DOC-021", "type": "feature-policy", "path": f"policies/{name}.md"}))
            self.commit()
        self.join("planning/one")
        self.join("planning/two")
        self.assertIn("서로 다른 문서가 같은 ID를 사용함", self.py("check_specs", ok=False))

    def test_cancel_tells_what_following_version_loses(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.merge(lambda: self.start("v2.1.0-1", B))
        self.cancel("v2.0.0")
        self.assertIn("v2.1.0이 이어받던 알파 spec.md(v2.0.0-1)이 v1.0.0-1 내용으로 돌아감", self.out)

    def test_failed_command_changes_nothing(self):
        self.merge(lambda: self.docs("deprecate", "FEAT-001", "v2.0.0", "--reason", "x"))
        self.assertIn("되살릴 수 없음", self.py("manage_docs", "restore", "DOC-001", "v2.0.0", ok=False))
        self.assertEqual(self.sh("git", "status", "--porcelain"), "")

    def test_resume_tells_what_changed_since_cancel(self):
        self.merge(lambda: self.start("v2.0.0-1", line="공유 기능"))
        self.cancel("v2.0.0")
        self.merge(lambda: self.add(f"{A}/v1.0.0/spec.md", "긴급 정정"))
        self.merge(lambda: self.start("v2.1.0-1", line="비교표"))
        self.branch()
        out = self.docs("restore", "FEAT-001", "v2.2.0", "--from", "v2.0.0")
        self.assertIn("+ - 비교표", out)
        self.assertIn("+ - 긴급 정정", out)
        self.assertNotIn("공유 기능", out)

    def test_undoing_deprecation_and_removal_keeps_content(self):
        self.merge(lambda: self.start("v2.0.0-1", line="새로 쓴 명세"), lambda: self.start("v2.0.0-1", name="policies/rule.md", line="새로 쓴 정책"))
        before = self.sh("git", "ls-tree", "-r", "HEAD", "features")
        for args in (("deprecate", "FEAT-001", "v2.0.0", "--reason", "x"), ("remove", "DOC-002", "v2.0.0")):
            self.merge(lambda: self.docs(*args))
            self.assertIsNone(self.show("v2.0.0", "DOC-002"))
            self.assertClean()
            self.merge(lambda: self.docs("restore", args[1], "v2.0.0"))
            self.assertHas("v2.0.0", "DOC-002", "새로 쓴 정책")
            self.assertClean()
        self.assertHas("v2.0.0", "DOC-001", "새로 쓴 명세")
        self.assertEqual([x.split()[2:] for x in self.sh("git", "ls-tree", "-r", "HEAD", "features").splitlines() if "manifest" not in x], [x.split()[2:] for x in before.splitlines() if "manifest" not in x])

    def test_unmerged_new_version_is_moved(self):
        self.branch()
        self.start("v2.0.0-1", line="새 기능")
        self.commit()
        self.assertIn("--carry", self.py("open_version", "v2.1.0", "FEAT-001", "spec.md", "--version", "v2.1.0-1", "--new", ok=False))
        self.py("open_version", "v2.1.0", "FEAT-001", "spec.md", "--version", "v2.1.0-1", "--new", "--carry")
        self.assertHas("v2.1.0", "DOC-001", "새 기능")
        self.assertFalse(os.path.exists(self.path(f"{A}/v2.0.0/spec.md")))
        self.assertClean()

    def test_conflict_is_reported_alone(self):
        self.write(f"{A}/v1.0.0/manifest.json", "<<<<<<< HEAD\n{")
        out = self.py("check_specs", ok=False)
        self.assertEqual(len([x for x in out.splitlines() if x.startswith("오류")]), 1)
        self.assertIn("병합 충돌", self.py("build_versions", ok=False))

    # PR 검사와 병렬 PR
    def pair(self, first):
        """v2.0.0을 시작하는 PR과 v1.0.0을 고치는 PR이 동시에 열린 상황"""
        self.branch("planning/new")
        self.start("v2.0.0-1")
        self.py("build_versions")
        self.commit()
        self.branch("planning/fix")
        text = self.read(f"{A}/v1.0.0/spec.md")
        self.write(f"{A}/v1.0.0/spec.md", text.replace("# 알파\n", "# 알파\n\n- 정정\n"))
        self.commit("🩹 fix: 정정")
        second = "planning/fix" if first == "planning/new" else "planning/new"
        self.join(first)
        out = self.join(second)
        self.assertHas("v1.0.0", "DOC-001", "- 정정")
        self.assertHasNot("v1.0.0", "DOC-001", "v2.0.0-1 내용")
        self.assertHasNot("v2.0.0", "DOC-001", "- 정정")
        self.assertIn("같은 수정이 필요한지 확인", out)
        self.assertClean()

    def test_parallel_fix_after_new_version(self):
        self.pair("planning/new")

    def test_parallel_fix_before_new_version(self):
        self.pair("planning/fix")

    def test_notice_when_old_version_gets_its_own_document(self):
        """뒤 버전이 따로 있는데 앞 버전 문서를 처음 만드는 경우. 병합 순서와 관계없이 안내"""
        self.merge(lambda: self.start("v2.0.0-1"))
        self.branch()
        self.start("v1.1.0-1")
        self.commit()
        self.assertIn("v2.0.0에는 이 문서가 따로 있음", self.py("check_commits", ok=False))

    def test_notice_when_both_are_new(self):
        for name, version in (("old", "v1.1.0-1"), ("new", "v2.0.0-1")):
            self.branch(f"planning/{name}")
            self.start(version)
            self.commit()
        self.join("planning/new")
        self.sh("git", "checkout", "-q", "planning/old")
        self.sh("git", "merge", "main", "-m", "main 합침", ok=False)
        self.py("build_versions")
        self.commit("main 합침")
        self.assertIn("v2.0.0에는 이 문서가 따로 있음", self.py("check_commits", ok=False))

    def test_notice_after_unnoticed_merge(self):
        for name, version in (("old", "v1.1.0-1"), ("new", "v2.0.0-1")):
            self.branch(f"planning/{name}")
            self.start(version)
            self.sh("git", "checkout", "-q", "--", "versions")
            self.sh("git", "clean", "-fdq", "versions")
            self.commit()
        self.join("planning/new")
        self.assertIn("v2.0.0에는 이 문서가 따로 있음", self.join("planning/old"))

    def test_lost_version_is_shown(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.branch()
        shutil.rmtree(self.path(f"{A}/v2.0.0"))
        self.py("build_versions")
        self.commit()
        self.assertIn("없어진 서비스 버전: v2.0.0", self.py("check_commits", ok=False))

    def test_parallel_notice_in_pull_request(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        self.branch()
        self.add(f"{A}/v1.0.0/spec.md", "정정")
        self.commit("🩹 fix: 정정")
        self.assertIn("v2.0.0에는 이 문서가 따로 있음", self.py("check_commits"))
        self.assertIn("오류 0건", self.join("planning/x"))

    def test_parallel_start_conflicts_only_in_lists(self):
        for name, base in (("a", A), ("b", B)):
            self.branch(f"planning/{name}")
            self.start("v2.0.0-1", base)
            self.py("build_versions")
            self.commit()
        self.join("planning/a")
        self.sh("git", "checkout", "-q", "planning/b")
        self.sh("git", "merge", "main", "-m", "main 합침", ok=False)
        self.assertEqual([x for x in self.sh("git", "diff", "--name-only", "--diff-filter=U").split() if not x.startswith("versions/")], [])
        self.py("build_versions")
        self.commit("main 합침")
        self.assertClean()
        for did in ("DOC-001", "DOC-005"):
            self.assertHas("v2.0.0", did, "v2.0.0-1 내용")

    def test_same_number_from_two_branches(self):
        for name in ("a", "b"):
            self.branch(f"planning/{name}")
            text = self.read(f"{A}/v1.0.0/spec.md")
            text = text.replace("# 알파", "# 알파 가") if name == "a" else text + "- b\n"
            self.write(f"{A}/v1.0.0/spec.md", text.replace("v1.0.0-1", "v1.0.0-2"))
            self.py("build_versions")
            self.commit()
        self.assertIn("오류 0건", self.join("planning/a"))
        self.sh("git", "checkout", "-q", "planning/b")
        self.assertIn("먼저 사용함", self.py("check_commits", ok=False))
        self.assertIn("두 PR이 모두", self.join("planning/b"))

    def test_impact(self):
        self.merge(lambda: self.start("v1.1.0-1", B))
        self.branch()
        self.add(f"{A}/v1.0.0/spec.md", "번호 유지 수정")
        self.commit()
        self.assertRegex(self.py("check_commits"), r"알파 spec\.md: 내용 변경 \(v1\.0\.0-1 유지\) · v1\.0\.0, v1\.1\.0")
        self.branch("planning/new")
        self.start("v2.0.0-1")
        self.py("build_versions")
        self.commit("🔧 chore: 새 버전")
        out = self.py("check_commits")
        self.assertIn("새 서비스 버전: v2.0.0", out)
        self.assertRegex(out, r"알파 spec\.md: 내용 변경 \(v1\.0\.0-1 → v2\.0\.0-1\) · v2\.0\.0\n")

    def test_prd_change_is_shown(self):
        self.branch()
        self.add("updates/v1.0.0/PRD.md", "범위")
        self.commit()
        self.assertIn("v1.0.0 PRD.md: 내용 변경", self.py("check_commits"))

    def test_deleting_file_by_hand_is_rejected(self):
        self.branch()
        os.remove(self.path(f"{A}/v1.0.0/policies/rule.md"))
        self.py("build_versions")
        self.commit()
        self.assertIn("삭제 기록 없이 사라짐", self.py("check_commits", ok=False))

    def test_tools_pass_checks(self):
        self.merge(lambda: self.start("v2.0.0-1"))
        works = [("a", "🔧 chore: 준비", lambda: self.py("open_version", "v3.0.0", "FEAT-001", "spec.md", "--version", "v3.0.0-1", "--new")),
                 ("b", "🔧 chore: 준비", lambda: self.docs("deprecate", "FEAT-002", "v2.0.0", "--reason", "중단")),
                 ("c", "🔧 chore: 준비", lambda: self.docs("remove", "DOC-002", "v2.0.0")),
                 ("d", "🔧 chore: 준비", lambda: self.docs("move", "DOC-002", "FEAT-002", "v2.0.0")),
                 ("e", "🔧 chore: 준비", lambda: self.docs("renumber", "v2.0.0", "v1.5.0")),
                 ("f", "🔧 chore: 준비", lambda: self.docs("drop", "DOC-001", "v2.0.0")),
                 ("g", "✏️ change: v2.0.0 취소", lambda: self.docs("cancel", "v2.0.0", "--reason", "중단"))]
        for name, title, work in works:
            self.branch(f"planning/{name}")
            work()
            self.commit(title)
            self.assertIn("오류 0건", self.py("check_commits", ok=False), name)
            self.assertClean()

    def test_backward_version_is_rejected(self):
        self.merge(lambda: self.py("open_version", "v1.0.0", "FEAT-001", "spec.md", "--version", "v1.0.0-3"))
        self.branch()
        self.write(f"{A}/v1.0.0/spec.md", self.read(f"{A}/v1.0.0/spec.md").replace("v1.0.0-3", "v1.0.0-2"))
        self.commit("🔧 chore: 뒤로")
        self.assertIn("뒤로 감", self.py("check_commits", ok=False))

    # Figma 갱신
    def test_refresh_figma_nodes(self):
        frame = f"{A}/v1.0.0/wireframe.json"
        before = self.read(frame)
        self.py("refresh_figma_nodes", "FEAT-001", "--from", "99", "--to", "20", "--page", "v1.0.0-2", "--write", ok=False)
        self.assertIn("open_version.py v2.0.0", self.py("refresh_figma_nodes", "FEAT-001", "--from", "10", "--to", "20", "--page", "v2.0.0-1", "--write", ok=False))
        self.assertEqual(self.read(frame), before)
        self.py("refresh_figma_nodes", "FEAT-001", "--from", "10", "--to", "20", "--page", "v1.0.0-2", "--file-key", "K2", "--file-name", "새 파일", "--write")
        data = json.loads(self.read(frame))
        self.assertEqual((data["version"], data["figma"]["file_key"], data["figma"]["page"]["url"], data["screens"][0]["frame_node_id"]),
                         ("v1.0.0-2", "K2", "https://www.figma.com/design/K2/?node-id=20-1", "20:2"))
        self.py("refresh_figma_nodes", "FEAT-001", "--from", "20", "--to", "30", "--page", "v1.0.0-2", "--write")
        self.py("open_version", "v2.0.0", "FEAT-001", "screen-description.md", "--version", "v2.0.0-1", "--new", "--carry")
        self.py("refresh_figma_nodes", "FEAT-001", "--from", "30", "--to", "40", "--page", "v2.0.0-1", "--write")
        self.assertEqual(json.loads(self.read(f"{A}/v2.0.0/wireframe.json"))["screens"][0]["frame_node_id"], "40:2")
        self.py("build_versions")
        self.assertClean()

    def test_old_notation(self):
        frame, spec = f"{A}/v1.0.0/wireframe.json", f"{A}/v1.0.0/spec.md"
        self.py("refresh_figma_nodes", "FEAT-001", "--from", "10", "--to", "20", "--page", "v.1.2 (26.01.01)", "--write")
        data = json.loads(self.read(frame))
        self.assertEqual((data["version"], data["figma"]["page"]["name"]), ("v1.0.0-2", "v.1.2 (26.01.01)"))
        self.write(spec, self.read(spec) + "\n- 원문: 화면설계서 v.3A.3\n")
        self.py("build_versions")
        out = self.py("check_specs")
        self.assertIn("v.1.2 → v1.0.0-2 변경 제안", out)
        self.assertIn("v.3A.3 → v3.1.0-3 변경 제안", out)
        self.assertIn("오류 0건", out)


if __name__ == "__main__":
    unittest.main()
