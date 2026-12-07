#!/usr/bin/env python3
"""当存在其他 base 为 main 的 open PR 时，阻止 feature 分支继续推进。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from _console_output import configure_stdio_utf8


def git(repo_root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo_root, text=True, encoding="utf-8").strip()


def current_branch(repo_root: Path) -> str:
    return os.environ.get("GITHUB_HEAD_REF") or os.environ.get("GITHUB_REF_NAME") or git(repo_root, "branch", "--show-current")


def parse_repo_slug(remote: str) -> str | None:
    """从常见 Git remote URL 提取 owner/repo；SSH host alias 也按路径解析。"""
    remote = remote.strip().rstrip("/")
    if not remote:
        return None
    if remote.endswith(".git"):
        remote = remote[:-4]
    if "://" in remote:
        path = urllib.parse.urlparse(remote).path.strip("/")
    elif ":" in remote:
        path = remote.split(":", 1)[1].strip("/")
    else:
        path = remote.strip("/")
    parts = [part for part in path.split("/") if part]
    if len(parts) < 2:
        return None
    return f"{parts[-2]}/{parts[-1]}"


def repository_slug(repo_root: Path, explicit: str | None) -> str | None:
    if explicit:
        return explicit
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    try:
        remote = git(repo_root, "config", "--get", "remote.origin.url")
    except (subprocess.CalledProcessError, OSError):
        return None
    return parse_repo_slug(remote)


def api_json(url: str, token: str | None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "agents-md-authoring-main-pr-gate",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def open_pull_requests(repo: str, token: str | None, api_base: str) -> list[dict]:
    pulls: list[dict] = []
    for page in range(1, 11):
        query = urllib.parse.urlencode({"state": "open", "per_page": "100", "page": str(page)})
        batch = api_json(f"{api_base.rstrip('/')}/repos/{repo}/pulls?{query}", token)
        if not isinstance(batch, list):
            raise RuntimeError("pulls API returned a non-list response")
        pulls.extend(batch)
        if len(batch) < 100:
            break
    return pulls


def is_own_main_pr(pr: dict, branch: str, repo: str) -> bool:
    head = pr.get("head") or {}
    head_repo = head.get("repo") or {}
    return head.get("ref") == branch and head_repo.get("full_name") == repo


def blocking_main_prs(pulls: list[dict], branch: str, repo: str, main_branch: str) -> list[str]:
    blocking: list[str] = []
    for pr in pulls:
        base = pr.get("base") or {}
        if base.get("ref") != main_branch:
            continue
        if is_own_main_pr(pr, branch, repo):
            continue
        head = pr.get("head") or {}
        blocking.append(f"#{pr.get('number')} {pr.get('title')!r} ({head.get('ref')} -> {base.get('ref')})")
    return blocking


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="git 仓库根目录，默认当前目录")
    parser.add_argument("--main-branch", default="main")
    parser.add_argument("--feature-prefix", default="feat/", help="需要门禁检查的 feature 分支前缀")
    parser.add_argument("--repo-slug", help="显式指定 owner/repo；优先于 GITHUB_REPOSITORY 和 remote.origin.url")
    parser.add_argument("--api-base", default=os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    parser.add_argument("--fail-closed", action="store_true", help="无法查询 open PR 时也失败；CI 环境默认如此")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    fail_closed = args.fail_closed or os.environ.get("CI") == "true"
    try:
        branch = current_branch(repo_root)
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"main PR gate 检查失败：无法确定当前分支：{exc}")
        return 1

    if not branch:
        print("main PR gate 检查失败：当前处于 detached HEAD 或无法确定分支名")
        return 1

    if not branch.startswith(args.feature_prefix):
        print(f"main PR gate 检查通过：{branch} 不是 {args.feature_prefix}* feature 分支")
        return 0

    repo = repository_slug(repo_root, args.repo_slug)
    if not repo:
        message = "无法确定 GitHub 仓库 owner/repo；请使用 --repo-slug 或设置 GITHUB_REPOSITORY"
        if fail_closed:
            print(f"main PR gate 检查失败：{message}")
            return 1
        print(f"main PR gate 警告：{message}；本地跳过，CI 仍应作为最终门禁")
        return 0

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        pulls = open_pull_requests(repo, token, args.api_base)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, RuntimeError, json.JSONDecodeError, OSError) as exc:
        if fail_closed:
            print(f"main PR gate 检查失败：CI/强制模式下无法查询 open PR：{exc}")
            return 1
        print(f"main PR gate 警告：本地无法查询 open PR（{exc}）；CI 仍应作为最终门禁")
        return 0

    blocking = blocking_main_prs(pulls, branch, repo, args.main_branch)
    if blocking:
        print(f"main PR gate 检查失败：存在其他 base 为 {args.main_branch} 的 open PR，必须先处理后再继续 feature 工作：")
        for item in blocking:
            print(f"- {item}")
        print(f"处理完成后：等待 {args.main_branch} CI 通过，同步最新 {args.main_branch}，并重新运行检查。")
        return 1

    print(f"main PR gate 检查通过：没有无关 open PR 以 {args.main_branch} 为目标")
    return 0


if __name__ == "__main__":
    sys.exit(main())
