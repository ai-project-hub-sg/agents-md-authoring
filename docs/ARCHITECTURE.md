# ARCHITECTURE

## 仓库结构

```text
agents-md-authoring/
├── AGENTS.md                         # 本仓库自身入口与稳定约束
├── README.md                         # 面向人的简介与使用入口
├── VERSION                           # 当前开发目标版本（SemVer）
├── CHANGELOG.md                      # 用户可见变化记录
├── .github/workflows/quality.yml     # GitHub Actions quality CI
├── author-drift-guard.json           # 机制 config（inert 提前落位：机器层未安装，声明先行；D-0047）
├── governance/                       # layer-4 实例数据（机器可读实例事实，非 canonical 文档）
│   └── identity-roster.jsonl         # 身份名单数据权威（identity-roster-jsonl-v1）
├── inbox/                            # 本地临时非权威输入（gitignore，条件目录，永不入库）
├── retained-inputs/                  # 授权保留的非权威输入材料（条件目录）
├── docs/                             # 本仓库治理与项目文档
│   ├── PROJECT_DISCOVERY.md          # 调研证据和共性问题提炼
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT.md
│   ├── TEST_PLAN.md
│   ├── PROJECT_STATUS.md
│   ├── DECISIONS.md
│   ├── GIT_GOVERNANCE.md
│   ├── GITHUB_OPERATIONS.md          # GitHub 操作 runbook 与项目身份/凭据边界
│   ├── COMMIT_MESSAGES.md
│   ├── CI_CD.md
│   ├── VERSIONING.md                 # 版本/tag/release 政策
│   ├── INFORMATION_AUTHORITY.md
│   ├── authority-registry.json
│   └── changes/                      # CR 变更控制
├── tests/                            # reference scripts 行为测试
└── skills/agents-md-authoring/
    ├── SKILL.md                      # agent 可调用的技能正文
    ├── governance-contract.json      # 机器可读治理契约（companion 接口）
    ├── references/                   # 深入原则、清单、复盘、commit 规范、contract 语义
    ├── assets/                       # 可复制模板
    └── scripts/                      # 可复制通用检查脚本
```

## 设计边界

- `SKILL.md` 是行为入口，必须短到可执行；细节在 references。
- `governance-contract.json` 是 companion/consumer 的机器枚举接口；人类解释权威仍是 `references/required-files.md`，两者由 `validate_governance_contract.py` 双向防漂移。
- contract consumer-ready 协议由三层组成：`references/governance-contract.md` 定义语义，`scripts/evaluate_governance_contract.py` + `references/governance-contract-test-vectors.json` 提供可执行求值参考，`references/governance-coverage.schema.json` / `governance-coverage.example.json` + `scripts/validate_governance_coverage.py` 定义并验证推荐 coverage artifact。
- `assets/` 是问题清单式模板，不是可直接发布的成品。
- `scripts/` 只提供通用高价值检查和 contract 协议参考实现，项目复制后必须按实际路径和豁免规则项目化。scripts 是同目录分发单元；`_console_output.py` 是 CLI stdout/stderr UTF-8 输出边界的内部 helper，不单独承载治理语义，复制入口脚本时必须连同所需 helper 复制或显式项目化等效实现。
- `docs/` 维护本仓库自身治理； skill 内容与仓库治理分离。
- `governance/` 是本仓库首个 layer-4 实例数据专属位置（CR-0039）：机器可读的实例事实（如 roster）与 canonical 文档分离；实例数据不进 `docs/`。机制 config（根 `author-drift-guard.json`）以 inert 状态提前落位——机器层（hook）未安装、声明先行，使 capability→mechanism→roster 绑定自始机器可读；mapping 切换时安装机器层即可，零项目文件编辑（D-0047 切换层设计）。
- `inbox/` 是纯本地临时输入区，永不入库；`retained-inputs/` 只放经用户明确授权保留的非权威输入材料。详细政策权威在 `docs/INFORMATION_AUTHORITY.md`。
- 项目版本（根 `VERSION`）与 contract version（`governance-contract.json` 内 `contract_version`）相互独立：前者描述产物演进，后者描述机器接口兼容性。

### 四层架构过渡状态（D-0042/CR-0038）

D-0042 批准的目标架构为四层：核心协议（core contract）、命名 Profiles、实现工具 companions、项目实例。当前处于过渡态：

- **active**：v1.x 单层 contract（`governance-contract.json` + `references/governance-contract.md`）。
- **draft 待激活**：v2 框架与首个 Profile（CR-0038）。spec prose（`references/governance-contract-v2.md`、`references/profiles/git-identity-governance.md`）字节已冻结并与 artifact hash 配对；机器 artifact 落稿于仓库根 `contract-draft/v2/`（skill-root 分发树外，对发现协议不可见），active 状态由位置表达——activation（纯 `git mv` 入 `<skill-root>/contract/v2/`）是 CR-0038 内阶段；consumer validation 为平行验证轨道，不再构成 activation 前置（2026-12-23 修订，依据 D-0043）；迁移设计文档（`references/governance-v1-v2-migration.md`）保留 `artifact-status` 标记至 activation 按普通文档维护。不接入 `SKILL.md` 路由。
- 后续阶段：v2 implementation/activation（Phase 2）→ 业务脚本迁往 `agents-md-governance-tools`（Phase 3，不属于 CR-0038）→ v1 退役（Phase 4，须 consumer 迁移完成前置，不属于 CR-0038）。

## 关键数据流

1. agent 接收“初始化/审计/重构/维护 AGENTS”的任务。
2. 读取项目事实和现有规则。
3. 按 principles 将事实分类。
4. 按 required-files 选择文档骨架。
5. 使用 assets 生成/修改文档。
6. 使用 scripts 做验证。
7. 将长期基线、未决问题、事故记录或外部事实索引写入目标项目 `PROJECT_STATUS`；执行状态现场查询，commit/PR/CI 验证证据分别写 commit message、PR body 和 Checks，不写例行验证流水。

## 技术选择

- Markdown：文档和 skill 主体。
- Python 标准库：检查脚本，避免额外依赖。
- 暂不强制 shell/PowerShell 安装器；用户可手动复制/链接 skill 目录。
