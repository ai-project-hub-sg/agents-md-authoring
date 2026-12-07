#!/usr/bin/env python3
"""只读现场状态报告：聚合本地 git 事实、CR artifact 与外部查询入口。

本脚本不写回仓库，不声称替代 git/GitHub/Checks 的权威；输出只是查询瞬间事实。
`--check-github` 只在显式要求时查询 GitHub API；token 只从运行环境变量
`GITHUB_TOKEN`/`GH_TOKEN` 读取，不打印、不写文件，也不读取本机凭据库。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from _console_output import configure_stdio_utf8

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    import check_external_status
except ImportError:  # pragma: no cover - 单独复制脚本时允许缺省
    check_external_status = None

CR_FILE_RE = re.compile(r"^CR-(\d{4})\.md$")
STATUS_RE = re.compile(r"^-\s*状态：\s*(\S+)", re.M)
TRACKING_RE = re.compile(r"^-\s*执行追踪：\s*(.*)$", re.M)
ISSUE_REF_RE = re.compile(r"#\d+\b")
DECISION_HEADING_RE = re.compile(r"^###\s*D-\d{4}\b", re.M)
DECISION_STATUS_RE = re.compile(r"^-\s*状态：\s*(\S+)", re.M)
GRANDFATHERED_CR_MAX = 20
TRACKING_TITLE_RE = re.compile(r"^\[tracking\] (CR-\d{4}|[a-z0-9][a-z0-9-]*):")
API_TIMEOUT = 10


def run_git(repo_root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", *args], cwd=repo_root,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace",
    )
    output = (proc.stdout or "").rstrip()
    if proc.returncode != 0:
        output = (output + " " + (proc.stderr or "").strip()).strip()
    return proc.returncode, output


def parse_status_porcelain(text: str) -> dict[str, int]:
    staged = unstaged = untracked = 0
    for line in text.splitlines():
        if not line:
            continue
        if line.startswith("??"):
            untracked += 1
            continue
        x = line[0] if len(line) > 0 else " "
        y = line[1] if len(line) > 1 else " "
        if x not in {" ", "?"}:
            staged += 1
        if y not in {" ", "?"}:
            unstaged += 1
    return {"staged": staged, "unstaged": unstaged, "untracked": untracked}


def parse_worktrees(text: str) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in text.splitlines() + [""]:
        if not line:
            if current:
                result.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        if key == "worktree":
            current["path"] = value
        elif key == "branch":
            current["branch"] = value.removeprefix("refs/heads/")
        elif key == "HEAD":
            current["head"] = value[:12]
    return result


def parse_cr_tracking(cr_id: str, text: str) -> dict[str, object]:
    number = int(cr_id)
    status_match = STATUS_RE.search(text)
    tracking_match = TRACKING_RE.search(text)
    raw = tracking_match.group(1).strip() if tracking_match else None
    issue = None
    exempt = False
    parse_state = "missing"
    if raw is not None:
        if not raw:
            parse_state = "empty"
        elif "用户豁免" in raw:
            parse_state = "exempt"
            exempt = True
        else:
            match = ISSUE_REF_RE.search(raw)
            if match:
                issue = int(match.group(0)[1:])
                parse_state = "issue"
            else:
                parse_state = "invalid"
    return {
        "cr": f"CR-{cr_id}",
        "number": number,
        "status": status_match.group(1).rstrip("。") if status_match else "unknown",
        "raw": raw,
        "issue": issue,
        "exempt": exempt,
        "parse_state": parse_state,
    }


def scan_cr_files(root: Path) -> list[dict[str, object]]:
    changes = root / "docs" / "changes"
    result: list[dict[str, object]] = []
    if not changes.exists():
        return result
    for path in sorted(changes.glob("CR-*.md")):
        match = CR_FILE_RE.match(path.name)
        if match:
            result.append(parse_cr_tracking(match.group(1), path.read_text(encoding="utf-8")))
    return result


def decision_status_counts(root: Path) -> dict[str, int]:
    path = root / "docs" / "DECISIONS.md"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    counts: dict[str, int] = {}
    for section in re.split(r"(?=^###\s*D-\d{4}\b)", text, flags=re.M):
        if not DECISION_HEADING_RE.search(section):
            continue
        match = DECISION_STATUS_RE.search(section)
        status = match.group(1).rstrip("。") if match else "unknown"
        counts[status] = counts.get(status, 0) + 1
    return counts


def missing_tracking_findings(cr_rows: list[dict[str, object]]) -> tuple[list[str], list[str]]:
    """返回 (missing-tracking-high-confidence, needs-review)。只使用仓库内可证明事实。"""
    high: list[str] = []
    review: list[str] = []
    for row in cr_rows:
        number = int(row["number"])
        state = str(row["parse_state"])
        cr = str(row["cr"])
        if number > 20 and state in {"missing", "empty", "invalid"}:
            high.append(f"{cr}: `执行追踪` 字段缺失、为空或不可解析（state={state}）")
        elif number <= 20 and state in {"empty", "invalid"}:
            review.append(f"{cr}: 历史 CR 出现新版 `执行追踪` 字段但无法解析；若重新进入实施需人工核对")
    return high, review


def recovery_required_signal(*, has_start: bool, has_handoff: bool, has_linked_pr: bool) -> str | None:
    """v1 语义桩：start 后无 handoff/linked PR 只提示 recovery-required，不判定崩溃。

    v1 不做线上 timeline 聚合；该纯函数用于锁定协议语义，v2 再由 GitHub timeline
    提供输入。三个输入都必须是已确认事实，未知时应由调用方报告 unavailable/needs-review。
    """
    if has_start and not has_handoff and not has_linked_pr:
        return "recovery-required"
    return None


def github_api(slug: str, path: str, token: str) -> tuple[str, object | str]:
    url = f"https://api.github.com/repos/{slug}{path}"
    request = urllib.request.Request(url)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("User-Agent", "agents-md-authoring-status-report")
    request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=API_TIMEOUT) as response:
            return "ok", json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return "unavailable", f"GitHub API 返回 HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return "unavailable", f"GitHub API 查询失败：{type(exc).__name__}"


def resolve_slug(repo_root: Path, remote: str) -> tuple[str | None, str]:
    code, remote_url = run_git(repo_root, "remote", "get-url", remote)
    if code != 0 or not remote_url:
        return None, ""
    if check_external_status is None:
        slug = None
    else:
        slug = check_external_status.parse_github_slug(
            remote_url,
            host_resolver=lambda host: check_external_status.resolve_github_host(host, None),
        )
    return slug, remote_url


def print_local_facts(repo_root: Path) -> None:
    print("== 本地派生事实 ==")
    code, branch = run_git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    print(f"branch: {branch if code == 0 else 'unavailable'}")
    code, head = run_git(repo_root, "rev-parse", "--short=12", "HEAD")
    print(f"HEAD: {head if code == 0 else 'unavailable'}")
    code, status = run_git(repo_root, "status", "--porcelain=v1")
    counts = parse_status_porcelain(status if code == 0 else "")
    print(f"worktree counts: staged={counts['staged']} unstaged={counts['unstaged']} untracked={counts['untracked']}")
    code, upstream = run_git(repo_root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    if code == 0 and upstream:
        print(f"upstream: {upstream}")
        code, ab = run_git(repo_root, "rev-list", "--left-right", "--count", f"{upstream}...HEAD")
        if code == 0:
            parts = ab.split()
            if len(parts) >= 2:
                print(f"ahead/behind: ahead={parts[1]} behind={parts[0]}")
        code, outgoing = run_git(repo_root, "rev-list", "--count", f"{upstream}..HEAD")
        print(f"outgoing commits vs upstream: {outgoing if code == 0 else 'unavailable'}")
    else:
        print("upstream: unavailable（当前分支无 upstream）")
    code, wt = run_git(repo_root, "worktree", "list", "--porcelain")
    if code == 0:
        rows = parse_worktrees(wt)
        print(f"worktrees: {len(rows)}")
        for row in rows:
            print(f"  - {row.get('branch', '(detached)')} @ {row.get('head', '?')}: {row.get('path', '?')}")


def print_artifact_overview(repo_root: Path, cr_rows: list[dict[str, object]]) -> None:
    print("\n== 仓库控制 artifact 概览 ==")
    cr_counts: dict[str, int] = {}
    for row in cr_rows:
        status = str(row["status"])
        cr_counts[status] = cr_counts.get(status, 0) + 1
    print("CR status counts: " + (", ".join(f"{k}={v}" for k, v in sorted(cr_counts.items())) or "none"))
    d_counts = decision_status_counts(repo_root)
    print("decision status counts: " + (", ".join(f"{k}={v}" for k, v in sorted(d_counts.items())) or "none"))


def print_tracking_scan(cr_rows: list[dict[str, object]]) -> tuple[list[str], list[str]]:
    print("\n== CR 执行追踪字段扫描 ==")
    if not cr_rows:
        print("未发现 CR 文件")
    for row in cr_rows:
        raw = row["raw"]
        display = raw if raw else "(missing)"
        boundary = ""
        if row["parse_state"] in {"missing", "empty", "invalid"} and int(row["number"]) <= GRANDFATHERED_CR_MAX:
            boundary = "; grandfathered"
        print(f"{row['cr']}: status={row['status']} tracking={display}{boundary} parse={row['parse_state']}")
    high, review = missing_tracking_findings(cr_rows)
    print("\n== missing-tracking reconciliation（仓库内可证明子集） ==")
    if high:
        for item in high:
            print(f"missing-tracking-high-confidence: {item}")
    else:
        print("missing-tracking-high-confidence: none")
    if review:
        for item in review:
            print(f"needs-review: {item}")
    else:
        print("needs-review: none")
    return high, review


def print_external_entries(slug: str | None, branch: str) -> None:
    print("\n== 外部查询入口 ==")
    if slug:
        print(f"actions: https://github.com/{slug}/actions")
        print(f"commit checks: https://github.com/{slug}/commits/{branch}")
        print(f"open PRs: https://github.com/{slug}/pulls")
        print(f"issues: https://github.com/{slug}/issues")
    else:
        print("unavailable: 无法从 remote 可靠解析 GitHub owner/repo")


def check_github(slug: str | None, cr_rows: list[dict[str, object]]) -> None:
    print("\n== GitHub 可选查询 ==")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not slug:
        print("unavailable: 无法解析 GitHub slug")
        return
    if not token:
        print("unavailable: 未在运行环境提供 GITHUB_TOKEN/GH_TOKEN；不读取本机凭据库")
        return
    refs = sorted({int(row["issue"]) for row in cr_rows if row.get("issue")})
    if not refs:
        print("issue refs: none")
    for number in refs:
        status, payload = github_api(slug, f"/issues/{number}", token)
        if status != "ok":
            print(f"issue #{number}: unavailable ({payload})")
            continue
        assert isinstance(payload, dict)
        print(f"issue #{number}: state={payload.get('state')} title={payload.get('title')}")
    status, payload = github_api(slug, "/pulls?state=open&per_page=100", token)
    if status == "ok" and isinstance(payload, list):
        print(f"open PR count: {len(payload)}")
    else:
        print(f"open PR count: unavailable ({payload})")
    status, payload = github_api(slug, "/actions/runs?per_page=1", token)
    if status == "ok" and isinstance(payload, dict):
        runs = payload.get("workflow_runs") or []
        if runs:
            run = runs[0]
            print(f"latest actions run: id={run.get('id')} status={run.get('status')} conclusion={run.get('conclusion')}")
        else:
            print("latest actions run: no-runs")
    else:
        print(f"latest actions run: unavailable ({payload})")
    status, payload = github_api(slug, "/issues?state=open&per_page=100", token)
    if status != "ok":
        print(f"open tracking issues: unavailable ({payload})")
        return
    assert isinstance(payload, list)
    tracking = [
        item for item in payload
        if isinstance(item, dict) and "pull_request" not in item and TRACKING_TITLE_RE.match(str(item.get("title", "")))
    ]
    print(f"open tracking issues recognized by title: {len(tracking)}")
    for item in tracking:
        print(f"  - #{item.get('number')}: {item.get('title')}")


def main() -> int:
    configure_stdio_utf8()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="git 仓库根目录")
    parser.add_argument("--remote", default="origin", help="远端名")
    parser.add_argument("--check-github", action="store_true", help="尝试用运行环境 token 查询 GitHub issue/PR 状态")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    code, inside = run_git(repo_root, "rev-parse", "--is-inside-work-tree")
    if code != 0 or inside.strip() != "true":
        print(f"不是 git 工作树：{repo_root}", file=sys.stderr)
        return 2

    print_local_facts(repo_root)
    cr_rows = scan_cr_files(repo_root)
    print_artifact_overview(repo_root, cr_rows)
    print_tracking_scan(cr_rows)
    slug, _remote_url = resolve_slug(repo_root, args.remote)
    _code, branch = run_git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    print_external_entries(slug, branch or "main")
    if args.check_github:
        check_github(slug, cr_rows)
    else:
        print("\n== GitHub 可选查询 ==\n未查询（需要 --check-github；token 只从运行环境读取）")
    print("\n提醒：以上是查询瞬间事实，不得原样写回 PROJECT_STATUS 或任何仓库内状态文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
