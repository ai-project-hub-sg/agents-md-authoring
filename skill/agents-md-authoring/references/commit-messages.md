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
Refs: <CR/issue/decision；没有可省略>
```

规则：

1. `type` 使用英文小写，便于工具解析。
2. `scope` 可选，使用英文短名词。
3. 摘要使用中文，具体说明“什么发生了怎样的变化”，不超过 72 字符。
4. 正文使用中文，至少一个短段落；重要变更应分点。
5. `验证：` 必填。没有验证必须说明原因，不能省略。
6. 涉及破坏性变化时，正文必须明确写出兼容影响、迁移或回滚方式。

## type 表

| type | 使用场景 |
|---|---|
| `feat` | 新增用户可见或 agent 可见能力 |
| `fix` | 修复缺陷、错误文档/错误行为 |
| `docs` | 只改文档，不改变行为 |
| `style` | 格式、排版，不改变语义 |
| `refactor` | 重构，不改变外部行为 |
| `test` | 增加/修改测试或验证脚本 |
| `chore` | 构建、工具、依赖、清理等非行为变化 |
| `ci` | CI/CD 配置与检查 |
| `perf` | 性能优化 |
| `revert` | 回滚既有提交 |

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

摘要应包含对象和变化方向，让 `git log --oneline` 本身有基本可读性。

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

## 验证行的写法

必须具体，不写空话。

差：

```text
验证：已测试
验证：没问题
验证：本地通过
```

好：

```text
验证：python -m py_compile scripts/check_commit_messages.py 通过；未运行 shell 测试（本机无 bash 环境）
验证：未运行（纯文档变更，无行为影响）；已执行 Markdown 链接检查 scripts/check_markdown_links.py
```

## AI 署名约束

除非项目明确允许，不要在 commit message 中加入：

- `Co-Authored-By: ... AI ...`
- `Generated with ...`
- AI 工具链接、bot 邮箱或表情署名。

具体要求必须服从项目的 `GIT_GOVERNANCE` / AGENTS 顶部政策。若政策是“每次单独询问”，未获当次明确同意不得添加。

## 机器检查建议

至少检查：

- subject 匹配允许的 type。
- subject 非空且不是禁用低信息词。
- 正文存在且达到最小长度。
- 包含 `验证：` 行。
- 不含 AI 署名模式（按项目政策）。
- 不泄露 token/private key。
- stdin/管道输入不依赖 Windows 控制台编码：读取原始字节后优先按 UTF-8/UTF-8 BOM 解码，失败时回退到 stdin 声明编码、系统 locale 和 GBK；诊断输出统一按 UTF-8 写入。
- git range 读取 commit 字节必须严格 UTF-8 解码：非法字节是编码损坏信号，不得用 `errors="replace"` 静默吞掉。
- 中文强制项目应检查摘要/正文含 CJK 字符：实测 Git for Windows 将非法字节按 Latin-1 转码为合法 UTF-8 mojibake（无 CJK），PowerShell 管道损坏产物为 ASCII `?`，两者只能靠 CJK 检查兜底。

写入侧 invariant（中文强制项目）：禁止经 PowerShell/cmd 管道（`echo 中文 | git commit -F -`）写入中文 commit message——PowerShell 5.1 向原生进程管道默认 ASCII 编码，中文在到达 git 前已丢失且事后不可检测。安全路径：`git commit -m`（宽字符命令行）、UTF-8 文件 + `git commit -F`、Git Bash heredoc。预防是唯一可靠防线，`?` 类损坏无法从结果反推。

可参考 `scripts/check_commit_messages.py`。
