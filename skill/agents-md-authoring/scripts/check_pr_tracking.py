#!/usr/bin/env python3
"""PR 侧 execution tracking reconciliation（窄范围 v2）。

只检查显式、可解释的 CR/PR/issue 元数据矛盾；不做 commit message 格式检查，
也不根据 branch、路径或自然语言质量推断 tracking 需求。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from _console_output import configure_stdio_utf8
from typing import Callable

CR_REF_RE = re.compile(r"\bCR-(\d{4})\b")
TRACKING_FIELD_RE = re.compile(r"^-\s*执行追踪：\s*(.*)$", re.M)
ISSUE_RE = re.compile(r"#(\d+)\b")
DECLARATION_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:tracking\s+issue|执行追踪)\s*[:：]\s*(.+?)\s*$",
    re.I | re.M,
)
TRACKING_SECTION_RE = re.compile(r"^##+\s*执行追踪\s*$", re.M)
HEADING_RE = re.compile(r"^##+\s+", re.M)
EXEMPTION_ASCII_WORDS = ("not needed", "no tracking", "none needed", "not required")
API_TIMEOUT = 20

FetchFunc = Callable[[str, str, str], tuple[str, object]]


@dataclass
class TrackingField:
    state: str
    issue: int | None = None
    raw: str = ""


@dataclass
class PRTrackingParse:
    cr_refs: list[str]
    declared_issues: list[int]
    exemption_declared: bool


@dataclass
class CRInfo:
    cr: str
    file_present: bool
    tracking: TrackingField | None = None


@dataclass
class Result:
    cr_refs: list[str]
    declared_issues: list[int] = field(default_factory=list)
    hard_failures: list[str] = field(default_factory=list)
    needs_review: list[str] = field(default_factory=list)
    unavailable: list[str] = field(default_factory=list)
    not_applicable: bool = False

    @property
    def ok(self) -> bool:
        return not self.hard_failures


def unique_ordered(values: list[int]) -> list[int]:
    seen: set[int] = set()
    out: list[int] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            out.append(value)
    return out


def contains_exemption(text: str) -> bool:
    lowered = text.lower()
    return "豁免" in text or any(word in lowered for word in EXEMPTION_ASCII_WORDS)


def parse_tracking_field(text: str) -> TrackingField:
    match = TRACKING_FIELD_RE.search(text)
    if match is None:
        return TrackingField("missing")
    raw = match.group(1).strip()
    if not raw:
        return TrackingField("missing", raw=raw)
    if contains_exemption(raw):
        return TrackingField("exemption", raw=raw)
    issue = ISSUE_RE.search(raw)
    if issue:
        return TrackingField("issue", issue=int(issue.group(1)), raw=raw)
    return TrackingField("invalid", raw=raw)


def tracking_sections(text: str) -> list[str]:
    matches = list(TRACKING_SECTION_RE.finditer(text))
    sections: list[str] = []
    for match in matches:
        following = HEADING_RE.search(text, match.end())
        end = following.start() if following else len(text)
        sections.append(text[match.end():end])
    return sections


def operative_markdown(text: str) -> str:
    """去掉 fenced code block 和 HTML comment，避免示例被当作真实声明。

    不去掉 inline code：项目实际也可能用 `` `CR-0029` `` 或 `` `Tracking issue: #42` ``
    作为正式声明；inline code 不应导致漏检。
    """
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def parse_pr_tracking(title: str, body: str) -> PRTrackingParse:
    title = operative_markdown(title)
    body = operative_markdown(body)
    combined = f"{title}\n{body}"
    cr_refs = sorted({f"CR-{num}" for num in CR_REF_RE.findall(combined)})
    declared: list[int] = []
    exemption = False

    for match in DECLARATION_RE.finditer(combined):
        value = match.group(1).strip()
        if contains_exemption(value):
            exemption = True
        declared.extend(int(num) for num in ISSUE_RE.findall(value))

    for section in tracking_sections(body):
        if contains_exemption(section):
            exemption = True
        # 在显式 `## 执行追踪` 小节内出现的 #N 视为声明；小节外的普通 Refs 不算。
        declared.extend(int(num) for num in ISSUE_RE.findall(section))

    return PRTrackingParse(cr_refs=cr_refs, declared_issues=unique_ordered(declared), exemption_declared=exemption)


def load_cr_infos(root: Path, cr_refs: list[str]) -> list[CRInfo]:
    infos: list[CRInfo] = []
    for cr in cr_refs:
        path = root / "docs" / "changes" / f"{cr}.md"
        if not path.exists():
            infos.append(CRInfo(cr=cr, file_present=False))
            continue
        infos.append(CRInfo(cr=cr, file_present=True, tracking=parse_tracking_field(path.read_text(encoding="utf-8"))))
    return infos


def evaluate_local(root: Path, title: str, body: str) -> tuple[Result, list[CRInfo]]:
    parsed = parse_pr_tracking(title, body)
    result = Result(cr_refs=parsed.cr_refs, declared_issues=parsed.declared_issues, not_applicable=not parsed.cr_refs)
    if not parsed.cr_refs:
        return result, []

    infos = load_cr_infos(root, parsed.cr_refs)
    if not parsed.declared_issues and not parsed.exemption_declared:
        result.hard_failures.append(
            "PR title/body 显式引用 CR，但没有机器可解析的 execution tracking 声明或豁免说明"
        )
    if len(parsed.declared_issues) > 1:
        result.needs_review.append(
            "PR 中出现多个不同 tracking issue 声明："
            + ", ".join(f"#{num}" for num in parsed.declared_issues)
        )

    expected_issues: list[int] = []
    exemption_crs: list[str] = []
    for info in infos:
        if not info.file_present:
            result.needs_review.append(f"{info.cr}: PR head 中找不到对应 CR 文件，可能是编号 typo 或 proposal 未随 PR 携带")
            continue
        assert info.tracking is not None
        if info.tracking.state == "issue":
            assert info.tracking.issue is not None
            expected_issues.append(info.tracking.issue)
        elif info.tracking.state == "exemption":
            exemption_crs.append(info.cr)
        else:
            result.needs_review.append(f"{info.cr}: `执行追踪` 字段缺失或不可解析")

    unique_expected = unique_ordered(expected_issues)
    if len(unique_expected) > 1:
        result.needs_review.append(
            "多个显式 CR 对应多个不同 tracking issue："
            + ", ".join(f"#{num}" for num in unique_expected)
        )

    if len(parsed.declared_issues) == 1 and len(unique_expected) == 1:
        declared = parsed.declared_issues[0]
        expected = unique_expected[0]
        if declared != expected:
            result.hard_failures.append(
                f"PR 声明 tracking issue #{declared}，但 CR 文件 `执行追踪` 字段指向 #{expected}"
            )

    if parsed.exemption_declared and unique_expected:
        result.needs_review.append(
            "PR 声明 tracking 豁免，但 CR 文件记录了 issue："
            + ", ".join(f"#{num}" for num in unique_expected)
        )
    if parsed.declared_issues and exemption_crs:
        result.needs_review.append(
            "PR 声明 tracking issue，但以下 CR 文件记录豁免：" + ", ".join(exemption_crs)
        )
    return result, infos


def github_api(slug: str, path: str, token: str) -> tuple[str, object]:
    url = f"https://api.github.com/repos/{slug}{path}"
    request = urllib.request.Request(url)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("User-Agent", "agents-md-authoring-pr-tracking")
    request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=API_TIMEOUT) as response:
            return "ok", json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return "not-found", {}
        detail = f"HTTP {exc.code}"
        if exc.code in {403, 429}:
            detail += " rate-limit-or-permission"
        return detail, {}
    except Exception as exc:  # 网络错误类型因平台而异；只输出类别，不输出环境或凭据
        return f"api-error:{type(exc).__name__}", {}


def relevant_issue_numbers(result: Result, infos: list[CRInfo]) -> list[int]:
    numbers = list(result.declared_issues)
    for info in infos:
        if info.tracking and info.tracking.state == "issue" and info.tracking.issue is not None:
            numbers.append(info.tracking.issue)
    return unique_ordered(numbers)


def verify_issues(result: Result, infos: list[CRInfo], slug: str | None, token: str | None, fetch: FetchFunc = github_api) -> None:
    numbers = relevant_issue_numbers(result, infos)
    if not numbers:
        return
    if not slug:
        result.unavailable.append("无法解析 GitHub owner/repo，未核验 tracking issue 存在性和状态")
        return
    if not token:
        result.unavailable.append("未提供 GITHUB_TOKEN/GH_TOKEN，未核验 tracking issue 存在性和状态")
        return
    for number in numbers:
        status, payload = fetch(slug, f"/issues/{number}", token)
        if status == "not-found":
            result.hard_failures.append(f"tracking issue #{number} 经 GitHub API 确认不存在或不可作为 issue 访问")
            continue
        if status != "ok":
            result.unavailable.append(f"tracking issue #{number}: GitHub API 查询不可用（{status}）")
            continue
        if not isinstance(payload, dict):
            result.unavailable.append(f"tracking issue #{number}: GitHub API 返回不可解析")
            continue
        if "pull_request" in payload:
            result.hard_failures.append(f"tracking 引用 #{number} 实际指向 PR，而不是 issue")
            continue
        if payload.get("state") == "closed":
            result.hard_failures.append(f"实施 PR 仍 open，但 tracking issue #{number} 已 closed")


def read_event_pr(event_path: Path) -> tuple[str, str, int | None]:
    data = json.loads(event_path.read_text(encoding="utf-8"))
    pr = data.get("pull_request") if isinstance(data, dict) else None
    if not isinstance(pr, dict):
        return "", "", None
    return str(pr.get("title") or ""), str(pr.get("body") or ""), pr.get("number")


def escape_annotation(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def render_text(result: Result) -> str:
    lines: list[str] = []
    if result.not_applicable:
        lines.append("not-applicable: PR title/body 未显式引用 CR-xxxx；不执行 tracking reconciliation")
    else:
        lines.append("CR refs: " + ", ".join(result.cr_refs))
        lines.append("tracking declarations: " + (", ".join(f"#{n}" for n in result.declared_issues) or "none"))
    for group, title in (
        (result.hard_failures, "hard fail"),
        (result.needs_review, "needs-review"),
        (result.unavailable, "unavailable"),
    ):
        lines.append(f"{title}: {len(group)}")
        lines.extend(f"- {item}" for item in group)
    lines.append("result: " + ("fail" if result.hard_failures else "pass"))
    return "\n".join(lines) + "\n"


def emit_github_actions(result: Result, text: str) -> None:
    for item in result.hard_failures:
        print(f"::error::{escape_annotation(item)}")
    for item in result.needs_review + result.unavailable:
        print(f"::warning::{escape_annotation(item)}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary:
        return
    path = Path(summary)
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    path.write_text(existing + "\n## PR tracking reconciliation\n\n```text\n" + text + "```\n", encoding="utf-8")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="PR head 的仓库 checkout")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"), help="GitHub owner/repo")
    parser.add_argument("--event-path", help="GitHub Actions webhook event JSON")
    parser.add_argument("--title", default="", help="离线 PR title")
    parser.add_argument("--body-file", help="离线 PR body UTF-8 文件")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--github-actions", action="store_true", help="输出 annotations 并写 GITHUB_STEP_SUMMARY")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None, fetch: FetchFunc = github_api) -> int:
    configure_stdio_utf8()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    title = args.title
    body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else ""
    if args.event_path:
        event_title, event_body, _number = read_event_pr(Path(args.event_path))
        title = title or event_title
        body = body or event_body

    result, infos = evaluate_local(Path(args.repo_root), title, body)
    if not result.not_applicable:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        verify_issues(result, infos, args.repo, token, fetch)

    text = render_text(result)
    if args.format == "json":
        payload = {
            "cr_refs": result.cr_refs,
            "tracking_declarations": result.declared_issues,
            "hard_failures": result.hard_failures,
            "needs_review": result.needs_review,
            "unavailable": result.unavailable,
            "not_applicable": result.not_applicable,
            "ok": result.ok,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(text, end="")
    if args.github_actions:
        emit_github_actions(result, text)
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
