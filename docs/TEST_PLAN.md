# TEST_PLAN

## 测试目标

验证本仓库作为 skill 源仓库是否满足：

1. 文档链接有效。
2. Python 检查脚本可编译、可运行。
3. commit message 检查器能识别合格/不合格样例。
4. secrets 扫描不明显误报本仓库教学示例。
5. authority registry 能作为示例运行。
6. 分支 ownership/freshness 与 open-main-PR gate 参考脚本具备基本行为证据。

## 测试矩阵

| 编号 | 场景 | 方法 | 期望 |
|---|---|---|---|
| T-001 | Python 语法 | `python -m py_compile skills/agents-md-authoring/scripts/*.py` | 全部编译通过 |
| T-002 | Markdown 链接 | 运行 `check_markdown_links.py .` | 无缺失本地链接 |
| T-003 | 高置信度 secrets | 运行 `check_secrets.py .` | 无真实秘密检出；教学示例不触发 |
| T-004 | authority registry | 运行 `check_doc_authority.py` | registry 中权威文档存在，扫描规则可执行 |
| T-005 | 合格 commit 样例 | stdin 输入中文摘要、正文、验证行 | 检查通过 |
| T-006 | 空正文 commit 样例 | stdin 输入仅首行 | 检查失败并提示正文为空 |
| T-007 | 缺验证行 commit 样例 | stdin 输入正文但无 `验证：` | 检查失败并提示缺验证 |
| T-008 | AI 署名样例 | stdin 输入 Co-Authored-By AI | 默认失败；显式 allow 后通过署名项 |
| T-009 | git range 检查 | `python skills/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .` | 能枚举提交并逐条检查，不把 format 参数误当 revision |
| T-010 | branch ownership 合成仓库 | `python tests/test_reference_scripts.py` 在临时 git 仓库中构造已登记路径、未登记路径、main 前进三种场景 | 登记路径通过；越权路径失败；main freshness 失败 |
| T-011 | main PR gate 纯函数 | `python tests/test_reference_scripts.py` import 后测试 repo slug 解析和 blocking PR 过滤 | 支持 github.com 与 SSH host alias；排除自己的 integration PR 和非 main base PR |
| T-012 | 分支模板实例化 | `validate_templates.py` 覆盖 BRANCHING 模板链接 | 模板实例化后的本地链接检查通过 |
| T-013 | version checker 样例 | `python tests/test_reference_scripts.py` 在临时目录分别测试合法 `0.1.0-dev`、非法版本、匹配/不匹配 release tag | 合法通过；非法和 tag 不一致失败 |
| T-014 | AGENTS mutation guard 合成仓库 | `python tests/test_reference_scripts.py` 构造分区/无分区 AGENTS 与 DECISIONS 证据场景 | 信息区新增放行；约束区 mutation 无证据失败、有证据通过；无标记文件保守失败；guard 自身修改失败 |
| T-015 | git policy 合成仓库 | `python tests/test_reference_scripts.py` 构造无远端、标准 SSH、SSH alias 存在/缺失、HTTPS 例外、token-in-URL、URL rewrite、repo-local identity 场景 | 无远端/合法 SSH 通过；缺失 alias、未批准 HTTPS、token-in-URL、SSH→HTTP(S) rewrite、缺本地身份失败；显式例外和完整身份通过；脚本测试进程清除 `GITHUB_*` 环境变量，避免 GitHub Actions 环境污染 synthetic repo |
| T-016 | 安装器行为 | `python tests/test_installer.py` 在临时目录构造合成 skill（含中文文件名），分别经 bash/pwsh 测试 copy/link/中文路径/空格路径/非空目标拒绝/force 备份/dry-run/摘除 link 不顺链删源 | copy 副本独立（互不影响）；link 一改全改；中文路径一等可用；危险操作安全语义成立；Windows 无 symlink 权限的 bash link 用例按平台能力探测跳过（Linux CI 完整运行） |
| T-017 | pre-push 门禁 | `python tests/test_reference_scripts.py` 合成 git 仓库：无信息量提交触发门禁 FAIL；空 outgoing range 时 commit 检查 vacuously 通过不误报 | bad commit 被门禁拦截；空范围不误 FAIL；dogfood 实测发现空范围 bug 已修复 |
| T-018 | merge commit 豁免 | `python tests/test_reference_scripts.py` 合成含英文 merge commit 的分叉仓库：默认豁免通过且透明提示；--include-merges 严格模式判失败；豁免后为空不报 usage error | 三层行为全部锁定（CR-0010） |
| T-019 | commit checker stdin 编码 | `python tests/test_reference_scripts.py` 以原始 bytes 输入 UTF-8/UTF-8 BOM/GBK 中文 commit message | UTF-8 在 GBK locale 下不误判；GBK 可回退解码；诊断输出可按 UTF-8 读取 |
| T-020 | GitHub Actions quality workflow | push 后查看 Actions 实际运行；本地仅解析 workflow YAML | workflow 能触发；各步骤通过或失败必须如实记录；未运行前不得宣称 CI 通过 |
| T-021 | 本仓库 version 检查 | `python skills/agents-md-authoring/scripts/check_version.py --repo-root .`；tag 模拟用 `--tag` 参数 | `0.1.0-dev` 合法通过；`-dev` 不得作为 release tag；tag 与 VERSION 不一致失败 |
| T-022 | governance contract 校验 | `python tests/test_reference_scripts.py` 合成 skill root：合法契约、重复 id、未知谓词、缺失资产、非法版本、双向漂移；另验证真实 contract | 合法通过；各类违规失败并指明原因；真实 contract 始终有效 |
| T-023 | PROJECT_STATUS 活状态语义 | `python tests/test_reference_scripts.py` 合成状态文件：干净人工控制基线、基线内 SHA/CI/过渡执行状态断言、旧版当前快照/验证快照 section、例行验证流水表、缺必备结构、resolved 问题滞留未决问题、事故乱序/非法状态 | 干净基线通过；外部实时值、过渡执行状态、旧版 section、例行验证流水、resolved 滞留和事故乱序/非法状态失败；`--require-sections` 缺结构失败 |
| T-024 | external status 现场查询 | `python tests/test_reference_scripts.py` 合成 git 仓库：slug 解析、离线模式、本地路径 remote 往返、mock GitHub API、token 不打印 | slug 解析正确含 SSH alias resolver；离线只输出本地事实；remote SHA 与本地一致性能识别；API 403/成功均如实报告；token 从不出现在输出 |
| T-025 | governance contract evaluator 与 test vectors | `python tests/test_reference_scripts.py` 执行 `references/governance-contract-test-vectors.json`：raw-bytes hash、`any/all/not` 嵌套、三态传播、unknown、unsupported MAJOR、未注册 predicate、MINOR 新 item 枚举；另测 CLI JSON 与 `--strict` | 所有向量得到期望结果；CLI 输出机器可读 JSON；事实 unknown 时 `evaluation.status=blocked`，strict 非零 |
| T-026 | governance coverage artifact | `python tests/test_reference_scripts.py` 校验 `references/governance-coverage.example.json` 正例，以及缺 item、额外 item、重复 item、waived 无证据、unknown 但 complete、hash 不一致、not applicable 缺理由/滥用 waived 负例 | example 通过；各类不一致失败并指明原因 |
| T-027 | commit 首行 72 显示列 | `python tests/test_reference_scripts.py` 直接测试 display width，并用中文宽字符构造 72/73 显示列 stdin 样例 | Wide/Fullwidth 按 2 列，Ambiguous 在中文语境下保守按 2 列；组合符/零宽格式字符按 0 列；72 列通过、73 列失败并提示显示列 |
| T-028 | 文档编号与决策状态一致性 | `python tests/test_reference_scripts.py` 合成重复/唯一 `T-xxxx` 编号、重复/非法状态 D heading、仅在 DECISIONS 正文提及但未定义的 D 引用 | 重复 T 编号失败；唯一编号通过；重复/非法 D heading 失败；只有 heading 才算已定义决策；未采用 T 编号不强制 |
| T-029 | commit 验证 section 宽容语法 | `python tests/test_reference_scripts.py` 直接测试 section 拆分，并用 stdin 构造同行冒号后空白、自由多行、项目符号多行+`Refs:`、空 section、仅空白、直接 `Refs:`、长验证内容冒充正文密度样例 | 同行/多行合法写法通过；空验证失败且诊断含合法示例；验证 section 不计入正文最小信息密度（CR-0018） |
| T-030 | commit-msg hook 样板 | `python tests/test_reference_scripts.py` 静态检查 `hooks/commit-msg` 将 message 文件接入 checker，在有 `sh` 时执行 `sh -n` 语法检查，并在合成仓库实测坏 message 阻止 commit、合格多行验证 section 放行 | hook 引用 checker、失败时说明 commit 未创建且强调 CI 最终权威；Unix/macOS 安装说明包含 `chmod +x`；shell 语法有效；坏 commit 不生成、好 commit 创建（CR-0018） |
| T-031 | execution tracking metadata 与 commit Refs | `python tests/test_reference_scripts.py` 合成 CR `执行追踪` 字段正负例、tracking 标题正则、组合 `Refs:` 可解析/空/无对象样例 | CR 编号 > 0020 缺字段/空/不可解析失败，有效 issue/用户豁免通过；标题 ASCII 冒号匹配、全角冒号不匹配；空或无对象 Refs 失败，组合 Refs 通过 |
| T-032 | report_project_status v1 | `python tests/test_reference_scripts.py` 合成 git/CR 仓库并直接测试解析函数、recovery-required 语义桩和 mock GitHub 输出；验证无 token 的 `--check-github` 只报告 unavailable 且退出码为 0 | 本地事实、CR 状态分布、字段扫描、missing-tracking 子集和查询入口可输出；token/API 不可用不转为门禁失败，输出不泄露 token |
| T-033 | skill 源仓库布局与 root-is-skill 豁免 | `python tests/test_reference_scripts.py` 合成顶层 `skills/`、monorepo `plugins/<p>/skills/`、单数/自定义容器、root-is-skill、点目录与依赖目录样例 | 合规容器通过；单数/自定义容器和默认 root-is-skill 失败；`--allow-root-is-skill` 只豁免根级 `SKILL.md` 并透明提示，不豁免坏容器；点目录/依赖目录剪枝；空仓库 vacuous pass |


## 验收边界

- 不要求在当前阶段测试所有目标项目；通用脚本只是参考实现。
- GitHub Actions 实际运行结果以 GitHub Actions 为准；本地验证不声称 CI 已通过。
- Markdown anchor 不在当前链接检查范围内，后续可增强。
- `check_git_policy.py` 的 SSH config 解析覆盖常见 `Host`/`HostName`/相对 `Include`，不声称完整实现 OpenSSH `Match`/tokens 语义；SSH 网络连通性不在本地测试中验证。

## 结果记录

实际执行结果不在本文件或 PROJECT_STATUS 维护例行运行日志：commit 创建前本地验证写对应 commit message 的 `验证：` section，PR 级验证写 PR body，CI 结果以 Checks/Actions 现场查询为准；失败、flake、环境事故或需后续处置的问题写 PROJECT_STATUS 事故记录/未决问题。
