# Commit Message 规范

本文件是 commit message 的唯一权威规范。检查脚本和本文件必须同步演进。

## 格式

```text
<type>(<scope>): <中文摘要>

<中文正文：为什么改、改了什么、边界/影响>

验证：<验证命令与结果；未验证则说明原因>
Refs: <CR/issue/decision 组合引用；没有可省略>
```

- type 英文小写：`feat|fix|docs|style|refactor|test|chore|ci|perf|revert`。
- scope 可选；机器字符集为小写 ASCII 字母或数字开头，后续可含小写 ASCII 字母、数字、`.`、`_`、`/`、`-`。
- 完整首行（含 type、可选 scope、`: ` 和摘要）显示宽度不超过 72 显示列；Wide/Fullwidth 字符计 2 列，Ambiguous 字符在中文项目语境下保守计 2 列，组合符和零宽格式字符计 0 列。
- 摘要中文，具体说明对象和变化。
- 正文中文，不能为空；重要变更应分点说明。
- `验证：` 必填。
- `Refs:` 可省略；涉及 CR、issue 或决策时应填写。execution tracking 的 CR 实施 commit 写 `Refs: CR-xxxx, #N`，有决策时并列 `D-xxxx`；非 CR tracked work 写 `Refs: #N`。

## type 语义

按主导变化选择 type：

| type | 使用场景 |
|---|---|
| `feat` | 新增用户、consumer 或 agent 可见能力 |
| `fix` | 修复可执行代码、脚本、检查器或流程机制的缺陷 |
| `docs` | 文档-only 变化；包括治理规则、流程语义、决策记录和文档归属澄清 |
| `style` | 格式、排版，不改变语义 |
| `refactor` | 重构，不改变外部行为 |
| `test` | 测试-only 或测试基础设施变化；生产检查脚本行为变化用 `feat`/`fix` |
| `chore` | 依赖整理、清理、构建辅助维护等无语义变化的杂务 |
| `ci` | CI/CD workflow、触发条件、流水线检查配置 |
| `perf` | 性能优化 |
| `revert` | 回滚既有提交 |

`docs` 与 `chore` 不混用：治理规则变化用 `docs`；无语义变化的维护杂务才用 `chore`。type 语义无法完全机器证明，checker 只检查枚举和结构。

## 摘要质量标准

禁止低信息量摘要：`更新文档`、`修复问题`、`优化结构`、`misc`、`wip`。参考实现的机器下限是摘要至少 4 个 Unicode 字符并检出 CJK 字符。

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

参考实现的默认机器下限是：排除 `验证：` section 后至少 30 个非空白 Unicode 字符，并能检出 CJK 字符。

`验证：` 是必填 section 起点，必须位于行首并使用全角冒号。验证内容可以写在同行（冒号后可有可选空白），也可以从下一行开始写一行或多行；项目符号和缩进只是推荐排版，不是机器门禁。验证 section 延伸到可选的 `Refs:` 行或 message 末尾，且必须有非空内容。

## merge commit 边界

`merge` 不是普通人工 commit 的合法 type。项目可以另外约定人工定制 merge commit 标题（例如 `merge(pr): ...`），但普通提交不得复用该 type。参考 checker 默认结构性豁免 merge commit；`--include-merges` 只是按普通人工 commit 规则检查 merge commit 的诊断严格模式，不是 merge message 的合格标准。

## AI 署名

服从 [GIT_GOVERNANCE](GIT_GOVERNANCE.md)。未获允许不得加入 `Co-Authored-By`、`Generated with`、AI 工具链接或 bot 邮箱。

## 机器检查

<填写检查命令，例如：`python scripts/check_commit_messages.py`>

建议项目提供 `commit-msg` hook 或等价的 commit 创建前检查；hook 只是本地便利层，不替代 pre-push 或 CI。

## `Refs:` 可解析性

`Refs:` 若存在，至少包含一个可解析对象（`CR-xxxx`、`D-xxxx` 或 `#N`）；没有引用时省略该行。tracking issue 更换时不重写旧 commit，后续 commit 改用新 issue。
