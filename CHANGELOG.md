# CHANGELOG

本文件记录本仓库已批准的用户可见变化。格式借鉴 [Keep a Changelog](https://keepachangelog.com/)，版本号遵循 [VERSIONING](docs/VERSIONING.md) 的 Semantic Versioning 规则。内部文档维护、状态快照更新等不逐条记录。

## [Unreleased] — 0.1.0-dev

### Added

- 初始 skill：`SKILL.md`、编写原则、必备文件清单、共性问题复盘、中文 commit 规范、Git 身份/远端传输规范、分支并行与 open-main-PR 门禁、AGENTS 约束区 mutation guard。
- 可复制模板：AGENTS、PROJECT_STATUS、DECISIONS、GIT_GOVERNANCE、COMMIT_MESSAGES、BRANCHING、REVIEW_GUIDE、VERSIONING、领域规则、authority registry、branch ownership。
- 通用检查脚本：Markdown 链接、模板实例化、secrets、文档权威、commit messages、git transport policy、分支 ownership/freshness、open-main-PR gate、AGENTS mutation guard、version/tag 一致性。
- 机器可读治理契约 `governance-contract.json` 与校验脚本 `validate_governance_contract.py`：companion/consumer skill 可动态枚举治理项，不再硬编码第二份治理清单（CR-0005）。
- governance contract consumer-ready 协议（CR-0012，contract `1.2.0`）：canonical hash 定义为原始字节 SHA-256；新增零依赖 reference evaluator `evaluate_governance_contract.py`、跨语言 test vectors、推荐 coverage artifact schema/example 与 `validate_governance_coverage.py`，并明确 companion 定位的 fail-closed 语义。
- 外部状态检查脚本 `check_project_status.py` 与 `check_external_status.py`：PROJECT_STATUS 禁止写入 CI/远端实时状态，外部事实改为现场查询（CR-0007；CR-0020 进一步取消例行验证快照）。
- 本仓库自身版本治理基线：`VERSION`、`docs/VERSIONING.md`、本 CHANGELOG 与 CI version 检查（CR-0006）。
- GitHub Actions quality CI：编译、链接、模板、secrets、authority、git policy、reference tests、commit messages、diff whitespace、mutation guard（CR-0004）。
- `hooks/commit-msg` 样板：commit 创建前运行 commit message checker，尽量让低价值格式错误在 commit 对象生成前失败；hook 是本地便利层，CI 仍是最终权威（CR-0018）。
- `docs/GITHUB_OPERATIONS.md` GitHub 操作 runbook：统一 issue/PR/merge/push/pull/fetch 的操作路径、项目身份绑定、SSH/API 通道语义、Windows credential 使用边界与失败停止点；本项目不使用 `gh`（CR-0019）。
- 只读现场状态报告脚本 `report_project_status.py` v1：聚合本地 git 事实、CR/决策 artifact 概览、CR `执行追踪` 字段扫描、仓库内可证明 missing-tracking 子集和外部查询入口；可选 `--check-github` 只读环境 token，不读取本机凭据库（CR-0020）。
- governance contract 新增谓词 `ships_agent_skills` 与条件治理项 `skill.repo-layout`，contract_version 升至 `1.5.0`：skill 源仓库分发侧技能容器必须命名为复数 `skills/`，MINOR 升级使 consumer 覆盖矩阵自动纳入（CR-0035）。
- 通用检查脚本 `check_skill_repo_layout.py`：机械扫描分发侧 `SKILL.md` 布局（单数 `skill/`、自定义容器名、root-is-skill 均失败），已接入 `check_prepush.py`；`references/required-files.md` 新增「skill 源仓库布局」权威小节，`references/common-pitfalls.md` 新增复盘条目（CR-0035）。
- `check_skill_repo_layout.py --allow-root-is-skill`：为刻意采用 root-is-skill 分发模式的项目提供显式项目化豁免；参数只豁免仓库根级 `SKILL.md`，不豁免单数/自定义容器，豁免决策证据仍归项目治理记录。
- contract v2 与 Profile 框架设计文档三份（CR-0038，**design-not-active**，不改变 active v1 行为）：`references/governance-contract-v2.md`（四层对象、`contract/v<major>/` 并存布局、capability/mapping 取代 target_path、core 谓词收敛至 3 个、Profile manifest 与 hash 语义、normativity 标记语法、forward compatibility 机器规则、v2 core 八条初始义务）、`references/governance-v1-v2-migration.md`（v1 十五项处置矩阵、consumer 双栈迁移路径、provided_assets 跨阶段双存在规则）、`references/profiles/git-identity-governance.md`（首个 Profile 设计：取值零硬编码准确语义、身份机制枚举、新引入扫描语义、结构矛盾硬报错/漂移人为确认两类检查门）。两份 spec prose 的首行评审期标记已在 artifact 落稿同提交按 v2 §9.3 逐字转换移除（题头替换为状态中性文本），此后 prose 字节冻结；不接入 `SKILL.md` 路由，activation 为 CR-0038 内阶段（原「2c 证据前置」已解除，见下条）。2b 实施同步落稿：`contract-draft/v2/` 机器 artifact（`core.json`、双 schema、零依赖 evaluator/validators、跨语言 test vectors，draft 位置对发现协议不可见）与 `profiles/git-identity-governance/profile.json` manifest。
- contract v2 迁移设计修订与外部依赖决策复盘（D-0043）：`references/governance-v1-v2-migration.md` 解除「consumer 验证先于 activation/active 切换」前置约束，consumer validation 改述为与 activation 平行推进的验证轨道（「activation 先于 v1 任何削弱」保留；Phase 4 前置不在修订范围）；`references/common-pitfalls.md` 新增「外部验证成为决策阻塞性前置」复盘条目。active v1 行为不变，v2 仍为 draft 未激活。
- `assets/AGENTS.template.md` 核心不变量通用清单新增「外部依赖不阻塞决策」条目（D-0045），原第 9 条项目特有占位符顺延为第 10 条；失败模式深度案例由 `references/common-pitfalls.md` 第 37 条承载，模板行保持克制。本仓 `AGENTS.md` 第 9 条原文不变。

### Changed

- governance contract MINOR 升级 `1.5.0`→`1.6.0`（CR-0037）：`core.docs-skeleton` 不再把 7 个 `docs/*` 固定路径作为必填 target_path 证据，改为「AGENTS.md+README.md 必备路径 + 文档骨架决策 + 人工复核事实域覆盖」组合证据，小项目合并文档形态不再被核心项机器误判；推荐标准骨架降级为 notes 说明。`agents.constraint-mutation-guard` 的 `scripts/check_agents_mutation.py` 从必填证据中移除，明确参考实现地位（等价自写实现同样满足）——契约与 notes 自述不再自相矛盾。证据语义只放宽不收紧，谓词与治理项 id 不变，consumer 无需同步修改。
- `SKILL.md` 瘦身恢复渐进披露（CR-0037）：必读清单改为按需路由索引，Git 治理细则与检查脚本枚举压缩为红线+指引；明示 scripts 分层——协议一致性工具（evaluate/validate_governance_* 与 test vectors）vs 业务检查参考实现（其余脚本，可复制可替换）。
- contract v2 activation（CR-0038 2d）：`contract-draft/v2/` 纯位置移动至 `skills/agents-md-authoring/contract/v2/`，artifact 与冻结 spec prose 字节不变，draft 期 hash 证据链随位置移动传递；v1 `governance-contract.json` 在兼容窗口内继续 active。`SKILL.md` 接入 v2 路由并修正 v2 工具位置与 coverage 强制性表述，`references/governance-contract.md` 改为双栈状态告示，`assets/AGENTS.template.md` / `GIT_GOVERNANCE.template.md` 身份治理写法改为机制+指针形式（吸收 issue #71 输入），`references/git-identity-and-remote-transport.md` 将漂移治理高标准指向 Profile。


- `PROJECT_STATUS` 模板与本仓库状态文档先重构为三层时间语义（CR-0007），随后由 CR-0020 进一步改为活状态权威模型：只保留状态使用规则、长期人工控制基线、外部事实索引、验证证据入口、未决问题和事故记录；取消例行验证快照，禁止过渡执行状态入库。
- `references/required-files.md` 建立运行时安装方式与来源的显式决策要求：copy/link 为语义平等的一等选择（copy=冻结快照+独立副本互不影响；link=即时生效+共享同源一改全改），治理要求是显式决策并理解语义，不强制特定来源（CR-0005/CR-0006 初建，CR-0008 修正框架）。
- 新增 `install.ps1`/`install.sh` 安装器：copy 默认、link 显式、中文/Unicode 路径一等支持、非空目标拒绝覆盖、force 先备份、非递归摘除 junction/symlink、dry-run；配套行为测试 `tests/test_installer.py`（CR-0008）。
- 新增 `LICENSE`：LGPL-2.1 only（CR-0008）。
- 新增 `check_prepush.py` 本地 pre-push 门禁与 `hooks/pre-push` 样板：一键镜像 CI，根治 commit 不合规 push 后 CI 失败的复发事故（CR-0009）。
- `check_commit_messages.py` 默认豁免 merge commit（`--include-merges` 可强制）：修复 GitHub 默认 merge commit message 误触 CI 失败（CR-0010）。
- 本项目自身 runtime link/main worktree 治理纠正（CR-0013）：固定版本使用 copy 并手动管理；所有 link 锚定唯一主 `main` 工作树；feature 开发使用独立 worktree；merge 后必须 fast-forward 本地 `main`。`references/common-pitfalls.md` 新增 link+frozen worktree 语义混淆复盘。
- commit message 规范一致性修正（CR-0014）：完整首行按 72 显示列检查，补齐 type/merge 语义边界和既有机器规则说明；`check_doc_lifecycle.py` 增加 TEST_PLAN `T-xxxx` 编号重复检查、D heading 唯一定义与状态枚举检查，`references/common-pitfalls.md` 新增规范/checker 漂移复盘。
- governance contract 新增 `docs.lifecycle-consistency` 治理项并升至 `1.3.0`（CR-0015）：CR/决策编号唯一定义、状态枚举与测试编号一致性成为 consumer 可枚举的机器治理要求。
- GitHub PR merge commit 身份政策确立（CR-0016/D-0021）：平台 merge commit 属不适用例外（集成点而非贡献者创作）；作者身份政策只约束本地创作提交，不维护豁免名单、不做 CI 强制扫描。
- pre-push hook GIT_* 环境泄漏事故追溯登记（CR-0017）：事故复盘、处置与教训永久记录于 `docs/changes/CR-0017.md`；根因修复已先行随 PR #15 合并。
- commit message `验证：` 语法宽容化（CR-0018/D-0023）：验证 section 允许同行、冒号后空白和自由多行写法，延伸到可选 `Refs:` 或 message 末尾；机器只强制 section 存在且非空，不再把首条内容必须同行作为门禁，减少 amend/rebase/force-push 类无效返工。
- execution tracking 协议（CR-0020/D-0025）：CR proposal 进入正式批准流程前建立 `[tracking] CR-xxxx:` issue，CR 文件记录 `执行追踪` 字段；T1 后实施 commit 使用组合 `Refs:`，PR 创建时声明执行追踪，issue closeout 记录结局；机器检查采用分层 reconciliation，不做自动 tracking context 硬推断。
- checker/validator/report/prepush 等 scripts CLI 自身 stdout/stderr 统一为 UTF-8 + replacement，并新增同目录内部 `_console_output.py` helper；Windows/CP936 capture 中中文诊断按 UTF-8 bytes 输出，复制 scripts 时需连同所需 helper 或显式项目化等效实现（CR-0034）。
- skill 源仓库技能目录从单数 `skill/` 更名为复数 `skills/`，对齐生态事实标准布局（runtime 发现路径、bare skills 仓库、plugin 规范、跨 agent 安装器），仓库引用同步原子更新（CR-0035）。

### Fixed

- `contract/v2/validate_core.py --help` 示例从 draft 期路径修正为 activation 后 active 布局，并保留多行示例格式；`--skill-root` 仅在 artifact 位于 skill-root 之外时需要显式提供。校验逻辑、协议语义、core/profile/spec hash 与 contract 版本均不变。
- `check_commit_messages.py` 的 `Refs:` 对象解析修正：`Refs: #N` 现在可按文档/模板承诺单独命中；嵌入式 `x#N`、带尾随字符的 `#Nx` 与空/自然语言 Refs 仍失败。
- `check_doc_authority.py` 增加 authority registry facts 最小键集、字段类型、重复 id 与权威路径前置校验；本仓 `resolved-questions-archive` 的错键与权威表孤立行已修正。
- `git-identity-governance` Profile spec 的 D2 背景移除 activation 后已失效的行号与“现行模板”表述，改为历史事实表述；义务文本、requirements、conformance 条款与适用范围不变。按 spec 非规范表述修正执行 PATCH 升级，profile version 为 `1.0.2`，`profile.json` 的 `spec_document.sha256` 同步更新。
