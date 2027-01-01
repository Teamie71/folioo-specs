"""서비스 버전·문서 버전을 읽고, 서비스 버전별 기준 문서를 찾는 공통 모듈.

문서는 features/<기능 폴더>/<서비스 버전>/에 있고, 그 서비스 버전에서 바뀐 문서만 있다.
어떤 서비스 버전에 없는 문서는 바로 앞 버전의 문서를 이어받는다. 취소한 버전은 건너뛴다.
삭제한 문서와 폐기한 기능은 그 버전 manifest.json의 removed[]·deprecated로 표시한다.
취소한 버전의 폴더는 그대로 두고 registry/canceled.json으로 구분한다.
모든 판단은 레포에 있는 파일만으로 하며 git 이력을 쓰지 않는다.
"""
import functools
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
DOCUMENT = re.compile(r"v(\d+)\.(\d+)\.(\d+)-([1-9]\d*)")
# 기능 폴더 / 서비스 버전 / 나머지
PLACE = re.compile(r"features/((FEAT-\d+)-[a-z0-9-]+)/(v\d+\.\d+\.\d+)(?:/(.*))?")
SCREEN = ("screen-description.md", "wireframe.json")
# 원문에 남아 있는 옛 표기(v.3·v.3A.3)의 서비스 버전 대응
LEGACY_SERVICE = {"1": "v1.0.0", "2": "v2.0.0", "3": "v3.0.0", "3A": "v3.1.0"}
LEGACY = re.compile(r"(?<![\w.])v\.(1|2|3A|3)(?:\.(\d+))?(?![\dA-Za-z])")


def service_key(value):
    m = SERVICE.fullmatch(value or "")
    return tuple(map(int, m.groups())) if m else None


def document_key(value):
    m = DOCUMENT.fullmatch(value or "")
    return tuple(map(int, m.groups())) if m else None


def service_of(value):
    """문서 버전의 서비스 버전 (v3.1.0-3 → v3.1.0)"""
    return value.rsplit("-", 1)[0] if document_key(value) else None


def new_notation(text):
    """옛 버전 표기를 새 표기로 변환 (v.3A.3 → v3.1.0-3)"""
    return LEGACY.sub(lambda m: LEGACY_SERVICE[m.group(1)] + (f"-{m.group(2)}" if m.group(2) else ""), text or "")


def page_version(name):
    """Figma 페이지 이름의 문서 버전"""
    m = DOCUMENT.match(new_notation(name))
    return m.group(0) if m else None


def front_matter(text):
    if not text.startswith("---\n"):
        return {}
    return {k: v.strip().strip("\"'") for k, v in re.findall(r"^(\w+):\s*(.*)$", text.split("---", 2)[1], re.M)}


def plain(text):
    """버전 표기·링크 주소·취소·폐기 안내를 뺀 본문"""
    body = text.split("---", 2)[2] if text.startswith("---\n") else text
    return re.sub(r"\]\([^)\s]*\)", "]()", re.sub(r"^> \*\*(폐기|취소|삭제)\*\*.*\n\n?", "", body, flags=re.M)).strip()


def git(*args):
    out = subprocess.run(["git", "-c", "core.quotepath=false", *args], capture_output=True, text=True, cwd=ROOT)
    if out.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def read_many(names):
    """'<커밋>:<경로>' 목록을 한 번에 읽는다. 없는 파일은 None."""
    if not names:
        return {}
    data = subprocess.run(["git", "cat-file", "--batch"], input="".join(n + "\n" for n in names).encode(), capture_output=True, check=True, cwd=ROOT).stdout
    result, pos = {}, 0
    for name in names:
        end = data.index(b"\n", pos)
        head = data[pos:end].split()
        if head[-1] == b"missing":
            result[name], pos = None, end + 1
        else:
            size = int(head[-1])
            result[name], pos = data[end + 1:end + 1 + size].decode("utf-8", "replace"), end + size + 2
    return result


def run(main):
    """읽을 수 없는 파일이 있으면 내용을 알려주고 멈춘다."""
    try:
        main()
    except ValueError as exc:
        sys.exit(f"오류: {exc}")


class Specs:
    """한 시점(rev, 없으면 작업 폴더)의 기획 문서"""

    def __init__(self, rev=None):
        self.rev = rev
        if rev:
            rows = [r.split("\t") for r in git("ls-tree", "-r", rev).splitlines()]
            self.blobs = {path: meta.split()[2] for meta, path in rows}
            self.files = sorted(self.blobs)
            wanted = [f for f in self.files if f.startswith(("features/", "updates/", "registry/", "decisions/")) and f.endswith((".md", ".json"))]
            texts = read_many([f"{rev}:{f}" for f in wanted])
            self.texts = {f: texts[f"{rev}:{f}"] for f in wanted}
        else:
            self.files = sorted(os.path.relpath(os.path.join(d, f), ROOT) for d, _, names in os.walk(ROOT) if "/.git" not in d for f in names)
            self.texts = {}
        self.features = {f["feature_id"]: f for f in self.json("registry/features.json")["features"]}
        self.canceled = {v["service_version"]: v for v in self.json("registry/canceled.json")["versions"]}
        self.contents = {}  # 문서 ID → 그 문서를 바꾼 서비스 버전별 문서 목록 (앞 버전부터)
        self.removed = {}  # 문서 ID → 삭제한 서비스 버전
        self.deprecated = {}  # 기능 ID → {폐기한 서비스 버전: 안내}
        self.kinds = {}  # (기능 폴더, 버전 폴더 안 경로) → 문서 ID
        for path in self.files:
            m = PLACE.fullmatch(path)
            if not m or not m.group(4):
                continue
            name, fid, service, rest = m.groups()
            if rest == "manifest.json":
                data = self.json(path)
                if data.get("deprecated"):
                    self.deprecated.setdefault(fid, {})[service] = {**data["deprecated"], "path": path}
                for did in data.get("removed", []):
                    self.removed.setdefault(did, []).append(service)
                found = [(d, d["path"]) for d in data.get("documents", []) if d["type"] == "reference-data"]
            elif path.endswith(".md"):
                found = [(front_matter(self.text(path)), rest)]
            elif rest == "wireframe.json":
                found = [(self.json(path), rest)]
            else:
                continue
            for meta, inside in found:
                did = meta.get("document_id")
                if did:
                    base = path[:-len(rest) - 1]
                    self.contents.setdefault(did, []).append({"id": did, "path": f"{base}/{inside}", "name": inside, "base": base, "feature": fid, "service": service, "version": meta.get("version")})
                    self.kinds.setdefault((name, inside), did)
        self.plans = {}  # PRD·IA 문서 ID → 문서
        for path in self.files:
            m = re.fullmatch(r"updates/(v[\d.]+)/(PRD|IA)\.md", path)
            if m:
                meta = front_matter(self.text(path))
                self.plans[meta.get("document_id")] = {"id": meta.get("document_id"), "path": path, "name": m.group(2) + ".md", "version": meta.get("version"), "feature": "", "service": m.group(1)}
        for docs in self.contents.values():
            docs.sort(key=lambda d: service_key(d["service"]))

    def text(self, path):
        if path not in self.texts:
            with open(os.path.join(ROOT, path), encoding="utf-8") as f:
                self.texts[path] = f.read()
        return self.texts[path]

    def json(self, path):
        try:
            return json.loads(self.text(path))
        except ValueError as exc:
            raise ValueError(f"{path}: JSON 형식 오류 ({exc}). 병합 충돌이 남아 있으면 먼저 해결") from exc

    @functools.cached_property
    def documents(self):
        """레포에 있거나 삭제 기록이 있는 모든 문서 ID"""
        return set(self.contents) | set(self.removed) | set(self.plans)

    @functools.cached_property
    def screens(self):
        """화면 ID → 그 화면을 설명하는 기능"""
        found = {}
        for docs in self.contents.values():
            for doc in docs:
                if doc["name"] == "screen-description.md":
                    for sid in re.findall(r"^## (SCR-\d+)", self.text(doc["path"]), re.M):
                        found.setdefault(sid, set()).add(doc["feature"])
        return found

    def next_id(self, prefix):
        """다음 새 ID. 삭제·취소한 문서와 본문에서 언급한 번호도 다시 쓰지 않음."""
        used = {int(n) for path in self.files if path.startswith(("features/", "updates/", "registry/", "decisions/")) and path.endswith((".md", ".json")) for n in re.findall(prefix + r"-(\d+)", self.text(path))}
        return f"{prefix}-{max(used, default=0) + 1:03d}"

    def resolve(self, did, service):
        """서비스 버전의 기준 문서. 그 버전에 없는 문서면 None."""
        target = service_key(service)
        usable = [d for d in self.contents.get(did, []) if service_key(d["service"]) <= target and d["service"] not in self.canceled]
        if not usable:
            return None
        best = usable[-1]
        ends = self.removed.get(did, []) + list(self.deprecated.get(best["feature"], {}))
        gone = any(service_key(best["service"]) <= service_key(v) <= target and v not in self.canceled for v in ends)
        return None if gone else best

    def deprecation(self, fid, service):
        """서비스 버전에서 기능이 폐기된 상태면 그 안내"""
        found = [v for v in self.deprecated.get(fid, {}) if service_key(v) <= service_key(service) and v not in self.canceled]
        alive = any(d["feature"] == fid for did in self.contents if (d := self.resolve(did, service)))
        return None if alive or not found else {**self.deprecated[fid][max(found, key=service_key)], "service": max(found, key=service_key)}

    @functools.cached_property
    def services(self):
        """레포에 나온 모든 서비스 버전 (앞 버전부터)"""
        found = set(self.canceled) | {p.split("/")[1] for p in self.files if p.startswith("updates/")}
        found |= {m.group(3) for p in self.files if (m := PLACE.fullmatch(p))}
        return sorted((f for f in found if service_key(f)), key=service_key)

    def sharing(self, doc):
        """이 문서를 기준으로 쓰는 서비스 버전"""
        return [s for s in self.services if s not in self.canceled and self.resolve(doc["id"], s) == doc]

    def later(self, doc):
        """같은 문서를 따로 둔 뒤 서비스 버전"""
        return [d for d in self.contents[doc["id"]] if service_key(d["service"]) > service_key(doc["service"]) and self.resolve(doc["id"], d["service"]) == d]

    def parts(self, doc):
        """문서에 딸린 파일. 와이어프레임은 화면요소·화면 이미지, Markdown은 본문이 쓰는 그 밖의 이미지 포함."""
        base, path = doc["base"], doc["path"]
        if doc["name"] == "wireframe.json":
            return [f for f in self.files if f in (path, f"{base}/elements.json") or f.startswith(f"{base}/assets/wireframes/")]
        if path.endswith("/"):
            return [f for f in self.files if f.startswith(path)]
        used = {os.path.normpath(os.path.join(os.path.dirname(path), x)) for x in re.findall(r"!\[[^\]]*\]\(([^):\s]+)\)", self.text(path))}
        return [f for f in self.files if f == path or (f in used and f.startswith(base + "/") and "/assets/wireframes/" not in f)]

    def identify(self, path):
        """파일이 속한 문서 ID. 화면요소·화면 이미지는 와이어프레임, 수집 정보는 기능명세."""
        m = PLACE.fullmatch(path.rstrip("/"))
        if not m or not m.group(4):
            return None
        name, _, _, rest = m.groups()
        for inside in (rest, rest + "/"):
            if (name, inside) in self.kinds:
                return self.kinds[name, inside]
        for (folder, inside), did in self.kinds.items():
            if folder == name and inside.endswith("/") and rest.startswith(inside):
                return did
        if rest.startswith(("elements.json", "assets/wireframes")):
            return self.kinds.get((name, "wireframe.json"))
        return self.kinds.get((name, "spec.md")) if rest == "manifest.json" else None

    def relocate(self, path, service):
        """파일 경로를 그 서비스 버전의 기준 문서 쪽 경로로 바꾼다. 그 버전에 없으면 None."""
        did = self.identify(path)
        doc = did and self.resolve(did, service)
        if not doc:
            return None
        rest = PLACE.fullmatch(path.rstrip("/")).group(4)
        return doc["path"] if rest == doc["name"].rstrip("/") else f"{doc['base']}/{rest}"

    def counterpart(self, path, service):
        """그 버전에 없는 기능의 문서를, 통합 전후의 같은 역할 문서로 바꾼다."""
        m = PLACE.fullmatch(path.rstrip("/"))
        pairs = [(fid, d["replaced_by"]) for fid, ends in self.deprecated.items() for d in ends.values() if d.get("replaced_by")]
        for old, new in pairs:
            other = new if m.group(2) == old else old if m.group(2) == new else None
            for did, docs in self.contents.items():
                doc = self.resolve(did, service)
                if other and doc and doc["feature"] == other and doc["name"] == (m.group(4) or "spec.md"):
                    return doc["path"]
        return None
