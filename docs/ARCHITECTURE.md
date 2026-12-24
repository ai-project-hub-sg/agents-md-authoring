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
    ├── governance-contract.json      # v1 legacy 机器可读治理契约（companion 接口）
    ├── contract/v2/                  # v2 active core artifact 与协议一致性工具
    ├── profiles/git-identity-governance/  # 首个 Profile manifest（opt-in 生效）
    ├── references/                   # 深入原则、清单、复盘、commit 规范、contract/profile 语义
    ├── assets/                       # 可复制模板
    └── scripts/                      # 可复制通用检查脚本与 v1 协议工具
```

## 设计边界

- `SKILL.md` 是行为入口，必须短到可执行；细节在 references。
- v1 `governance-contract.json` 是 v1 companion/consumer 的机器枚举接口；人类解释权威仍是 `references/required-files.md`，两者由 `validate_governance_contract.py` 双向防漂移。v2 机器枚举权威是 `contract/v2/core.json`，不按 v1 item/target_path 结构解析。
- 兼容窗口内 contract consumer-ready 协议双栈并存：v1 legacy artifact 是根 `governance-contract.json`，语义/工具链见 `references/governance-contract.md`、`scripts/evaluate_governance_contract.py`、`references/governance-contract-test-vectors.json`、`references/governance-coverage.schema.json` / `governance-coverage.example.json` 与 `scripts/validate_governance_coverage.py`；v2 core artifact 位于 `contract/v2/core.json`，语义权威为 `references/governance-contract-v2.md`，协议一致性工具同居 `contract/v2/`。v1 保持 active，退役属 Phase 4。
- `assets/` 是问题清单式模板，不是可直接发布的成品。
- `scripts/` 只提供通用高价值检查和 v1 contract 协议参考实现，项目复制后必须按实际路径和豁免规则项目化；v2 协议一致性工具在 `contract/v2/`。scripts 是同目录分发单元；`_console_output.py` 是 CLI stdout/stderr UTF-8 输出边界的内部 helper，不单独承载治理语义，复制入口脚本时必须连同所需 helper 复制或显式项目化等效实现。
- `docs/` 维护本仓库自身治理； skill 内容与仓库治理分离。
- `governance/` 是本仓库首个 layer-4 实例数据专属位置（CR-0039）：机器可读的实例事实（如 roster）与 canonical 文档分离；实例数据不进 `docs/`。机制 config（根 `author-drift-guard.json`）以 inert 状态提前落位——机器层（hook）未安装、声明先行，使 capability→mechanism→roster 绑定自始机器可读；mapping 切换时安装机器层即可，零项目文件编辑（D-0047 切换层设计）。
- `inbox/` 是纯本地临时输入区，永不入库；`retained-inputs/` 只放经用户明确授权保留的非权威输入材料。详细政策权威在 `docs/INFORMATION_AUTHORITY.md`。
- 项目版本（根 `VERSION`）与 contract versions 相互独立：前者描述产物演进；v1/v2 机器接口兼容性分别由 `governance-contract.json` 与 `contract/v2/core.json` 内 `contract_version` 描述。

### 四层架构过渡状态（D-0042/CR-0038）

D-0042 批准的目标架构为四层：核心协议（core contract）、命名 Profiles、实现工具 companions、项目实例。当前处于过渡态：

- **active（legacy）**：v1.x 单层 contract（`governance-contract.json` + `references/governance-contract.md`），在兼容窗口内继续可消费。
- **active（v2）**：v2 core artifact 已按 CR-0038 2d 从仓库根 `contract-draft/v2/` 纯位置移动至 `<skill-root>/contract/v2/`，artifact 与 spec prose 字节未改，draft 期 hash 证据链随位置移动传递；语义权威为 `references/governance-contract-v2.md`，首个 Profile `git-identity-governance` 仍以项目 opt-in 为生效前提。consumer validation 为平行验证轨道，不是 activation 前置（D-0043）。
- 后续阶段：业务脚本迁往 `agents-md-governance-tools`（Phase 3，不属于 CR-0038）→ v1 退役（Phase 4，须 consumer 迁移完成前置，不属于 CR-0038）。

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
