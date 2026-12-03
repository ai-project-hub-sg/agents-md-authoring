# Commit Message 规范

本文件是本仓库 commit message 的唯一权威规范。检查脚本和本文件必须同步演进。

## 格式

```text
<type>(<scope>): <中文摘要>

<中文正文：为什么改、改了什么、边界/影响>

验证：<验证命令与结果；未验证则说明原因>
Refs: <CR/issue/decision；没有可省略>
```

- type 英文小写：`feat|fix|docs|style|refactor|test|chore|ci|perf|revert`。
- scope 可选，英文短名词。
- 摘要中文，具体说明对象和变化，不超过 72 字符。
- 正文中文，不能为空；重要变更应分点说明。
- `验证：` 必填。

## 摘要质量标准

禁止低信息量摘要：`更新文档`、`修复问题`、`优化结构`、`misc`、`wip`。

好的摘要应让 `git log --oneline` 能判断基本意图，例如：

```text
docs: 明确 AGENTS 状态与权威来源边界
fix(commit): 阻止空正文提交进入检查通过状态
```

## 正文质量标准

正文至少回答：

1. 为什么改。
2. 改了什么关键行为/契约/文档归属。
3. 不改什么、兼容影响、风险或后续事项。

## AI 署名

当前政策见 [GIT_GOVERNANCE](GIT_GOVERNANCE.md)：每次单独询问。未获用户当次明确同意，不得加入 `Co-Authored-By`、`Generated with`、AI 工具链接或 bot 邮箱。

## 机器检查

```bash
git log --format=%B -n 1 | python skill/agents-md-authoring/scripts/check_commit_messages.py --stdin
```

## 写入侧编码 invariant（中文必须经安全通道写入 git）

中文 commit message 是本仓库强制要求；以下约束的不是中文本身，而是会损坏中文的传输路径。

2026-12-03 本机实测（CR-0011）：

| 写入路径 | 结果 | 结论 |
|---|---|---|
| `git commit -m "中文"`（Git Bash / PowerShell 均测） | 正确 UTF-8 | 安全 |
| UTF-8 文件 + `git commit -F file` | 正确 UTF-8 | 安全 |
| Git Bash heredoc/管道 | 正确 UTF-8 | 安全（本仓库常规做法） |
| PowerShell/cmd `echo 中文 \| git commit -F -` | 中文变 `?` 或 Latin-1 mojibake | **禁止** |

规则：

1. **禁止经 PowerShell/cmd 管道向 git 传递中文 commit message**（`echo`/`Write-Output` 管道）；推荐 `-m`、UTF-8 文件 + `-F` 或 Git Bash heredoc。
2. 机器检查三层：`--git-range` 模式严格 UTF-8 解码（非法字节直接 FAIL）；摘要和正文必须含 CJK 字符——实测 Git for Windows 会把非法字节按 Latin-1 转码为合法 UTF-8 mojibake（无 CJK），PowerShell 管道损坏产物为 ASCII `?`，两者都靠 CJK 检查兜底，严格 UTF-8 检查覆盖其他平台/工具链的原始字节场景。
3. 控制台输出的显示层 mojibake 属 cosmetic，不影响 git 中存储的字节，不在检查范围内。

## merge commit 豁免

`check_commit_messages.py` 在 `--git-range` 模式下默认豁免 merge commit（机器生成的集成点，不适用人工创作的中文/信息密度规范）：透明提示跳过数量，`--include-merges` 可强制检查。豁免后 range 无人工提交时 vacuously 通过。背景：GitHub 自动生成的 `Merge pull request ...` message 是全英文机器文本，曾导致 main 上两个 merge commit CI 失败（CR-0010）。人工 commit 的要求不变。

## push 前检查 outgoing 提交

CI 用 `--git-range <base>..HEAD` 检查增量提交；本地应对等使用，而不是只检查既有历史。标准做法：push 前运行 `python skill/agents-md-authoring/scripts/check_prepush.py --repo .`（自动解析 upstream/origin/main 基准，镜像 CI 全部检查）。0 个 outgoing 提交时 commit 检查 vacuously 通过。详见 [DEVELOPMENT](DEVELOPMENT.md) 的 push 前门禁一节。
