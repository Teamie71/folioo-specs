#!/usr/bin/env python3
"""PR에 포함된 커밋·브랜치·PR 제목이 AGENTS 「커밋」·「브랜치」 기준을 따르는지 읽기 전용으로 검사한다.

사용: python3 scripts/check_commits.py [--base origin/main] [--head HEAD]
CI에서는 BASE_SHA·HEAD_SHA·HEAD_REF·PR_TITLE 환경 변수를 사용한다.
오류가 있으면 종료 코드 1. 유형 판단(fix·add 등)이 맞는지는 검사하지 않는다.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TYPES = ("✨ add", "✏️ change", "🩹 fix", "🔍 clarify", "📌 decision", "🔧 chore")
TITLE = re.compile(r"^(" + "|".join(re.escape(t) for t in TYPES) + r")(\([^()]+\))?: \S")
CONTENT_TYPES = ("add", "change", "fix", "clarify")
# 기록·연결 파일: 내용 커밋에 섞이면 안 됨
RECORD = re.compile(r"(^|/)(manifest\.json|elements\.json|wireframe\.json)$|^registry/")
PLANNING_MD = re.compile(r"^(features|updates|policies)/.*\.md$")
FRONT_MATTER_KEY = re.compile(r"^[+-](version|source_version|update_id|document_id|document_type|feature_id):")
# planning/<대상>-<작업명>: 대상은 기능·문서 ID(FEAT-003·UPD-003A)나 대문자로 시작하는 문서명(IA·PRD), 생략 가능.
# 작업명은 영문 소문자·숫자·하이픈. chore/<작업명>.
BRANCH = re.compile(r"^(planning/([A-Z][A-Za-z0-9]*(-\d{3}[A-Z]?)?-)?[a-z0-9]+(-[a-z0-9]+)*|chore/[a-z0-9]+(-[a-z0-9]+)*)$")

errors, warnings = [], []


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=os.environ.get("BASE_SHA") or "origin/main")
    parser.add_argument("--head", default=os.environ.get("HEAD_SHA") or "HEAD")
    parser.add_argument("--branch", default=os.environ.get("HEAD_REF"))
    parser.add_argument("--pr-title", default=os.environ.get("PR_TITLE"))
    args = parser.parse_args()

    branch = args.branch or git("rev-parse", "--abbrev-ref", args.head).strip()
    if branch not in ("HEAD", "main") and not BRANCH.match(branch):
        errors.append(f"브랜치 이름 형식 오류 ({branch}): planning/<대상>-<작업명> 또는 chore/<작업명>")
    if args.pr_title is not None and not TITLE.match(args.pr_title):
        errors.append(f"PR 제목 형식 오류 ({args.pr_title}): `이모지 유형: 한글 변경 요약`")

    shas = git("rev-list", "--no-merges", "--reverse", f"{args.base}..{args.head}").split()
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
            records = [f for f in files if RECORD.search(f)]
            if records:
                errors.append(f"{label}: 내용 커밋에 기록 파일 포함, chore 커밋으로 분리 ({', '.join(records[:3])})")
            md = [f for f in files if PLANNING_MD.match(f)]
            if any(FRONT_MATTER_KEY.match(line) for line in changed_lines(sha, md)):
                warnings.append(f"{label}: 내용 커밋에서 front matter 버전·출처 변경. 기록 커밋으로 분리할 대상인지 확인")
        if kind == "chore":
            md = [f for f in files if PLANNING_MD.match(f)]
            body = [line for line in changed_lines(sha, md) if not FRONT_MATTER_KEY.match(line)]
            if body:
                warnings.append(f"{label}: chore 커밋이 기획 문서 본문 {len(body)}줄 변경. 기획 내용이 바뀌지 않았는지 확인")

    for w in warnings:
        print(f"경고: {w}")
    for e in errors:
        print(f"오류: {e}")
    print(f"커밋 {len(shas)}개 검사 완료: 오류 {len(errors)}건, 경고 {len(warnings)}건")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
