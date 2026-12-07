# Commit Message 规范（中文正文、英文 type）

## 为什么需要规范

commit message 是项目记忆，不只是提交表单。低信息量 commit 会让后续无法回答：

- 这次为什么改？
- 改了哪些行为或边界？
- 哪些验证做过，哪些没做？
- 出问题时该不该回滚？
- 这次提交和哪个决策/CR/修复有关？

只写 `fix: bug`、`docs: update`、`refactor: cleanup`，对后续开发几乎没有帮助。

## 基本格式

采用 Conventional Commits 兼容结构：

```text
<type>(<scope>): <中文摘要>

<中文正文：为什么改、改了什么、边界/影响>

验证：<验证命令与结果；未验证则说明原因>
Refs: <CR/issue/decision 组合引用；没有可省略>
```

规则：

1. `type` 使用英文小写，便于工具解析。
2. `scope` 可选；推荐机器字符集为小写 ASCII 字母或数字开头，后续可含小写 ASCII 字母、数字、`.`、`_`、`/`、`-`。
3. 摘要使用中文，具体说明“什么发生了怎样的变化”。
4. **完整首行**（含 type、可选 scope、`: ` 和摘要）显示宽度不超过 72 显示列。
5. 正文使用中文，至少一个短段落；重要变更应分点。
6. `验证：` 必填。没有验证必须说明原因，不能省略。
7. 涉及破坏性变化时，正文必须明确写出兼容影响、迁移或回滚方式。

### 72 显示列

72 是终端/email patch 可读性传统，不是 Git 硬限制。中文是宽字符，按 Unicode 字符数计算会偏离该规则的原始目的。推荐按完整首行计算显示宽度：

- Unicode East Asian Wide/Fullwidth 字符计 2 列；
- East Asian Ambiguous 字符在中文项目语境下按宽字符保守计 2 列；
- 其他字符默认计 1 列；
- 组合符和零宽格式字符计 0 列。

这是一种零依赖工程近似，不声称完整覆盖所有 grapheme cluster 或字体排版差异。`docs(governance): ` 等前缀也占用宽度。

## type 表

按主导变化选择 type。`docs` 与 `chore` 不应混用：治理规则和流程语义变化是 `docs`；无语义变化的维护杂务才是 `chore`。

| type | 使用场景 |
|---|---|
| `feat` | 新增用户、consumer 或 agent 可见能力；包括新检查机制、contract 能力、安装器能力或工具功能 |
| `fix` | 修复可执行代码、脚本、检查器、安装器或流程机制的缺陷/误判 |
| `docs` | 文档-only 变化；包括治理规则、流程语义、决策记录、CR、审核规则、文档归属澄清。即使治理文档会影响 agent 行为，只要没有改可执行实现，仍用 `docs` |
| `style` | 格式、排版、空白，不改变语义 |
| `refactor` | 重构，不改变外部行为 |
| `test` | 测试-only 或测试基础设施变化；生产检查脚本的行为变化用 `feat`/`fix`，不是 `test` |
| `chore` | 依赖整理、清理、构建辅助维护等不改变文档语义或代码行为的杂务 |
| `ci` | CI/CD workflow、触发条件、流水线检查配置 |
| `perf` | 性能优化 |
| `revert` | 回滚既有提交 |

混合变更按主导语义效果选择；必要时拆分提交。不要用 `chore` 承载治理规则变化，也不要用 `docs` 隐藏脚本行为变化。checker 只能验证 type 是否在枚举内，不能证明 type 语义选择正确。

不要使用 `misc`、`update`、`tmp`、`wip` 作为 type 或摘要主体。

## 摘要写法

差：

```text
docs: 更新文档
fix: 修复问题
refactor: 优化结构
```

好：

```text
docs: 明确 AGENTS 状态与权威来源边界
fix(commit): 阻止空正文提交进入检查通过状态
refactor(skill): 拆分模板生成与既有项目审计流程
```

摘要应包含对象和变化方向，让 `git log --oneline` 本身有基本可读性。参考实现的机器下限是至少 4 个 Unicode 字符并检出 CJK 字符；通过下限不代表信息质量合格。

## 正文必须包含的信息

正文不需要写很长，但必须足够支撑后续回看。推荐三段式：

```text
为什么：<问题/动机/用户决策>
改了什么：<关键行为、文件或契约变化>
边界/影响：<不改什么、兼容性、风险、后续事项>
```

示例：

```text
docs: 明确 AGENTS 状态与权威来源边界

根文件过去同时承担入口、状态和细节规范，导致阶段信息容易过期，
同一批准状态也会在多个文档中重复维护。本次将稳定原则保留在入口，
把当前状态和批准证据分别归位，降低后续会话误读风险。

只调整文档治理结构，不改变任何脚本行为；状态类事实的唯一权威
来源为 PROJECT_STATUS，批准证据仍记录在 DECISIONS。

验证：python scripts/check_commit_messages.py --stdin 通过；Markdown 链接人工抽查通过
```

参考实现的默认机器下限是：排除 `验证：` section 后至少 30 个非空白 Unicode 字符，并能检出 CJK 字符。该下限可用 `--min-body-chars` 调整；它只是防空洞兜底，不代表正文质量合格。

## 验证 section 的写法

必须具体，不写空话。机器可识别的最低要求是：`验证：` 位于行首并使用全角冒号；验证内容可以写在同行（冒号后可有可选空白），也可以从下一行开始写一行或多行。验证 section 延伸到可选的 `Refs:` 行或 message 末尾，去除空白后必须有内容。项目符号和缩进只是推荐排版，不是机器门禁。

差：

```text
验证：已测试
验证：没问题
验证：本地通过
```

好（同行）：

```text
验证：python -m py_compile scripts/check_commit_messages.py 通过；未运行 shell 测试（本机无 bash 环境）
```

好（多行）：

```text
验证：
- python -m py_compile scripts/check_commit_messages.py — 通过
- python scripts/check_markdown_links.py . — 通过
- 未运行 shell 测试（本机无 bash 环境）
```

推荐把验证 section 放在正文末尾、`Refs:` 前。机器只检查 section 存在且非空；验证是否真实、具体、足够覆盖风险，仍是提交者和审核者的责任。

## `Refs:` 组合引用

`Refs:` 是可选行首语义引用。涉及 CR、tracking issue 或决策时，应在同一行用逗号组合可解析对象，例如：

```text
Refs: CR-0020, #22, D-0025
```

execution tracking 场景下：CR 工作的 T1 后实施 commit 写 `Refs: CR-xxxx, #N`，有决策时并列 `D-xxxx`；非 CR tracked work 写 `Refs: #N`。issue 更换时不重写旧 commit，后续 commit 改用新 issue。参考 checker 不根据上下文硬推断“必须写哪个 Refs”；但若该行存在，至少应包含 `CR-xxxx`、`D-xxxx` 或 `#N` 之一，否则不是可机器使用的语义证据。

## merge commit 边界

`merge` 不是普通人工 commit 的合法 type。项目可以另外约定人工定制 merge commit 标题（例如 `merge(pr): ...`），但那是 merge commit 的展示约定，不应被普通提交复用。

参考 checker 在 git range 模式默认**结构性豁免** merge commit：按 Git 父提交数量识别，不判断 message 是平台默认文本还是人工定制文本。原因是 merge commit 是集成点，实质内容应由被合并的普通提交和 merge 后核对流程承载。

`--include-merges` 是诊断严格模式：按普通人工 commit 规则检查 merge commit。它不是 merge message 的合格标准，也不应默认作为 CI 门禁；平台默认英文 merge message 或不符合普通 type 枚举的 `merge(pr): ...` 在该模式下失败属于预期。

## AI 署名约束

除非项目明确允许，不要在 commit message 中加入：

- `Co-Authored-By: ... AI ...`
- `Generated with ...`
- AI 工具链接、bot 邮箱或表情署名。

具体要求必须服从项目的 `GIT_GOVERNANCE` / AGENTS 顶部政策。若政策是“每次单独询问”，未获当次明确同意不得添加。

## 机器检查建议

至少检查：

- subject 匹配允许的 type。
- scope 字符集符合项目规范。
- 完整首行不超过 72 显示列；Wide/Fullwidth 字符按 2 列计算，Ambiguous 字符在中文项目语境下保守按 2 列计算。
- subject 非空且不是禁用低信息词。
- 摘要和正文能检出 CJK 字符（中文强制项目）。
- 正文存在且达到最小信息密度下限。
- 包含行首、全角冒号、非空的 `验证：` section；验证内容可以在冒号后同行，也可以从下一行开始自由多行书写，section 延伸到可选 `Refs:` 行或 message 末尾。
- `Refs:` 若存在，至少包含一个可解析对象（`CR-xxxx`、`D-xxxx` 或 `#N`）；空 `Refs:` 或完全无对象的引用不是有效语义证据。
- 不含 AI 署名模式（按项目政策）。
- 不泄露 token/private key。
- stdin/管道输入不依赖 Windows 控制台编码：读取原始字节后优先按 UTF-8/UTF-8 BOM 解码，失败时回退到 stdin 声明编码、系统 locale 和 GBK；诊断输出统一按 UTF-8 写入。
- git range 读取 commit 字节必须严格 UTF-8 解码：非法字节是编码损坏信号，不得用 `errors="replace"` 静默吞掉。
- 中文强制项目应检查摘要/正文含 CJK 字符：实测 Git for Windows 将非法字节按 Latin-1 转码为合法 UTF-8 mojibake（无 CJK），PowerShell 管道损坏产物为 ASCII `?`，两者只能靠 CJK 检查兜底。

写入侧 invariant（中文强制项目）：禁止经 PowerShell/cmd 管道（`echo 中文 | git commit -F -`）写入中文 commit message——PowerShell 5.1 向原生进程管道默认 ASCII 编码，中文在到达 git 前已丢失且事后不可检测。安全路径：`git commit -m`（宽字符命令行）、UTF-8 文件 + `git commit -F`、Git Bash heredoc。预防是唯一可靠防线，`?` 类损坏无法从结果反推。

检查时机建议：低价值格式错误应尽量在 commit 创建前失败。可提供 `commit-msg` hook 样板调用 checker；agent 未安装 hook 时应先把拟定 message 写入 UTF-8 文件，运行 `check_commit_messages.py --file`，通过后再 `git commit -F`。hook 只是本地便利层，可被 `--no-verify` 绕过；pre-push 是第二层，CI 仍是最终权威。

可参考 `scripts/check_commit_messages.py`。
