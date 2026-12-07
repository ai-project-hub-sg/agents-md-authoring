# Commit Message 规范

本文件是本仓库 commit message 的唯一权威规范。检查脚本和本文件必须同步演进。`skills/agents-md-authoring/references/commit-messages.md` 是可复用 guidance，`assets/COMMIT_MESSAGES.template.md` 是下游项目模板；三者语义必须保持一致。

## 格式

```text
<type>(<scope>): <中文摘要>

<中文正文：为什么改、改了什么、边界/影响>

验证：<验证命令与结果；未验证则说明原因>
Refs: <CR/issue/decision；没有可省略>
```

- type 英文小写：`feat|fix|docs|style|refactor|test|chore|ci|perf|revert`。
- scope 可选；机器字符集为小写 ASCII 字母或数字开头，后续可含小写 ASCII 字母、数字、`.`、`_`、`/`、`-`。
- 完整首行（含 type、可选 scope、`: ` 和摘要）显示宽度不超过 **72 显示列**。
- 摘要中文，具体说明对象和变化。
- 正文中文，不能为空；重要变更应分点说明。
- `验证：` 必填。
- `Refs:` 可省略；涉及 CR、issue 或决策时应填写。属于 execution tracking 的 CR 实施 commit 写组合引用 `Refs: CR-xxxx, #N`；有对应决策时继续并列 `D-xxxx`。非 CR tracked work 写 `Refs: #N`。

### 72 显示列的计算口径

72 来自 80 列终端和 email/patch 工作流的可读性传统，本质是显示宽度约束，不是 Git 的硬限制。为避免中文宽字符失真，本仓库按**完整首行**计算显示宽度：

- Unicode East Asian Wide/Fullwidth 字符计 2 列；
- East Asian Ambiguous 字符在中文项目语境下按宽字符保守计 2 列；
- 其他字符默认计 1 列；
- 组合符和零宽格式字符计 0 列；
- 这是零依赖工程近似，不声称覆盖所有 grapheme cluster 或字体排版差异。

`docs(governance): ` 这类前缀也占用显示宽度；摘要不能只按自身字符数判断是否超长。

## type 语义

按**主导变化**选择 type。type 语义无法由 checker 机器证明；checker 只检查枚举、结构、宽度、信息下限、CJK、验证行、高置信度 AI 署名模式和高置信度秘密模式。

| type | 使用场景 |
|---|---|
| `feat` | 新增用户、consumer 或 agent 可见能力；包括新检查机制、contract 能力、安装器能力或 workflow 之外的工具功能 |
| `fix` | 修复可执行代码、脚本、检查器、安装器或流程机制的缺陷/误判 |
| `docs` | 文档-only 变化；包括治理规则、流程语义、决策记录、CR、审核规则、文档归属澄清。即使治理文档会影响 agent 行为，只要没有改可执行实现，仍用 `docs` |
| `style` | 格式、排版、空白，不改变语义 |
| `refactor` | 代码重构，不改变外部行为 |
| `test` | 测试-only 或测试基础设施变化；生产检查脚本的行为变化用 `feat`/`fix`，不是 `test` |
| `chore` | 依赖整理、清理、构建辅助维护等不改变文档语义或代码行为的杂务 |
| `ci` | CI/CD workflow、触发条件、流水线检查配置 |
| `perf` | 性能优化 |
| `revert` | 回滚既有提交 |

混合变更按主导语义效果选择；必要时拆分提交。不要用 `chore` 承载治理规则变化，也不要用 `docs` 隐藏脚本行为变化。

## 摘要质量标准

禁止低信息量摘要：`更新文档`、`修复问题`、`优化结构`、`misc`、`wip`。机器检查还要求摘要至少 4 个 Unicode 字符，并能检出 CJK 字符。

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

机器检查的最低下限是：排除 `验证：` section 后，正文至少 30 个非空白 Unicode 字符，并能检出 CJK 字符。该下限可用 checker 的 `--min-body-chars` 调整；通过下限不代表正文质量合格。

`验证：` 是必填 section 起点，必须位于行首并使用全角冒号。验证内容可以写在同行（冒号后可有可选空白），也可以从下一行开始写一行或多行；项目符号和缩进只是推荐排版，不是机器门禁。验证 section 延伸到可选的 `Refs:` 行或 message 末尾，且必须有非空内容。推荐把验证 section 放在正文末尾、`Refs:` 前。

两种写法都合法：

```text
验证：python tests/test_reference_scripts.py 通过
```

```text
验证：
- python tests/test_reference_scripts.py — 通过
- python skills/agents-md-authoring/scripts/check_prepush.py --repo . — 通过
```

低信息内容（如 `验证：已测试`、`验证：没问题`）仍属质量不合格；机器只检查 section 存在且非空，不能证明验证真实或具体。

## `Refs:` 语义与 execution tracking

`Refs:` 是可选的行首语义引用，不是排版装饰，也不是强制 trailer 系统。涉及 CR、tracking issue 或决策时，应把机器可解析对象写在同一行，用逗号分隔：

```text
Refs: CR-0020, #22, D-0025
```

含义边界：

1. CR tracked work 的 T1 后实施 commit 写 `Refs: CR-xxxx, #N`；有对应决策时并列 `D-xxxx`。
2. 非 CR tracked work 写 `Refs: #N`。
3. proposal issue 已存在时，CR proposal 相关 commit 也推荐引用。
4. tracking issue 更换时不重写旧 commit；后续 commit 改用新 issue，并在 issue/PR/CR 中说明迁移关系。
5. v1 不做自动 tracking context 硬推断：checker 不把缺失 `Refs:` 变成泛化 pre-push/CI 硬失败；缺失发现依靠 CR `执行追踪` 字段、PR 声明、report reconciliation 和 merge 前停止点。若 `Refs:` 存在但完全不含 `CR-xxxx`、`D-xxxx` 或 `#N` 这类可解析对象，应视为低质量语义证据并在提交前修正。

## AI 署名

当前政策以 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) 的 AI 署名一节为唯一权威；本文件不复制当前枚举值。未获该政策允许，不得加入 `Co-Authored-By`、`Generated with`、AI 工具链接或 bot 邮箱。

## 机器检查

检查最近一条提交：

```bash
git log --format=%B -n 1 | python skills/agents-md-authoring/scripts/check_commit_messages.py --stdin
```

commit 创建前推荐先把拟定 message 写入 UTF-8 文件，检查通过后再提交：

```bash
python skills/agents-md-authoring/scripts/check_commit_messages.py --file <message-file>
git commit -F <message-file>
```

本仓库提供 `hooks/commit-msg` 样板，可复制为 `.git/hooks/commit-msg`（Unix/macOS 复制后需 `chmod +x`）后在 commit 创建前自动检查；hook 只是本地便利层，可被 `--no-verify` 绕过，CI 仍是最终权威。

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

## merge commit 语义与豁免

`merge` **不是**普通人工 commit 的合法 type，不在上方 type 枚举中。本仓库历史中使用的 `merge(pr): ...` 只是人工定制 merge commit 标题的展示约定，不表示普通提交可以使用 `merge` type。

`check_commit_messages.py` 在 `--git-range` 模式下默认**结构性豁免** merge commit：它按 Git 父提交数量识别 merge commit，不判断 message 是平台默认文本还是人工定制文本。豁免理由是 merge commit 是集成点，实质性人工创作和验证责任属于被合并的普通提交以及 merge 后核对流程；该豁免透明提示跳过数量，豁免后 range 无人工提交时 vacuously 通过。

虽然机器门禁结构性豁免 merge commit，人工/API 定制 merge message 仍必须有可读正文：为什么合并、包含什么、验证证据、后续阶段和 tracking 引用；不得只写 `Refs:`。平台默认英文 update-branch merge 不作为本仓库可接受的定制 merge 叙述。

`--include-merges` 是诊断严格模式：它把 merge commit 也按普通人工 commit 规则检查。它不是本仓库 merge message 的合格标准，也不是 CI 门禁；因此平台默认英文 `Merge pull request ...` 或不符合普通 type 枚举的 `merge(pr): ...` 在该模式下失败都属于预期。背景：GitHub 默认 merge message 曾被普通规则误判为 CI 失败（CR-0010）。人工 commit 的要求不变。

## push 前检查 outgoing 提交

CI 用 `--git-range <base>..HEAD` 检查增量提交；本地应对等使用，而不是只检查既有历史。标准做法：push 前运行 `python skills/agents-md-authoring/scripts/check_prepush.py --repo .`（自动解析 upstream/origin/main 基准，镜像 CI 全部检查）。0 个 outgoing 提交时 commit 检查 vacuously 通过。详见 [DEVELOPMENT](DEVELOPMENT.md) 的 push 前门禁一节。
