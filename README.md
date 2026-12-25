# agents-md-authoring

[![quality](https://github.com/ai-project-hub-sg/agents-md-authoring/actions/workflows/quality.yml/badge.svg)](https://github.com/ai-project-hub-sg/agents-md-authoring/actions)

`agents-md-authoring` 是一个 agent skill，用来指导新项目或既有项目编写、重构和长期维护根目录 `AGENTS.md`。

> badge 只是动态引用的便捷入口；CI 的权威证据是 commit/PR 的 Checks 和 GitHub Actions run 本身。

它解决的问题不是“写一份看起来更完整的 AGENTS.md”，而是让 `AGENTS.md` 成为稳定、可续接、可验证的项目操作入口：

- 稳定规则与易变状态分离。
- 每条事实只有一个权威来源。
- agent 知道开始前读什么、修改后写到哪里。
- Git、commit、CI/CD、分支、秘密信息、审批和变更控制不再靠临场记忆。
- 能通过脚本和 CI 检查的规则，不只依赖自然语言提醒。

## 适用场景

- 初始化一个新项目的 `AGENTS.md` 和基础文档骨架。
- 审计既有项目的 `AGENTS.md` 是否过厚、过期、缺入口或互相矛盾。
- 将散落在对话中的约束沉淀为文档地图、状态登记、Git 治理和 commit 规范。
- 为长期并行开发、分支集成、CI/CD、版本控制建立最低限度治理。

不适用于：替项目决定产品需求、代替代码审查、或在没有读取项目事实的情况下机械套模板。

## 快速使用

把本仓库中的 `skills/agents-md-authoring/` 作为技能目录链接或复制到你的 agent 技能库，然后在需要编写/重构 `AGENTS.md` 时调用：

```text
使用 agents-md-authoring 审计这个项目并重构 AGENTS.md
```

技能正文入口：

```text
skills/agents-md-authoring/SKILL.md
```

推荐先阅读：

1. `skills/agents-md-authoring/references/principles.md`
2. `skills/agents-md-authoring/references/required-files.md`
3. `skills/agents-md-authoring/references/common-pitfalls.md`
4. `skills/agents-md-authoring/references/commit-messages.md`
5. `skills/agents-md-authoring/references/git-identity-and-remote-transport.md`

模板在 `skills/agents-md-authoring/assets/`，通用检查脚本在 `skills/agents-md-authoring/scripts/`；其中包括 commit、文档权威、git remote transport/SSH alias、分支 ownership/freshness 与 open-main-PR gate 等参考实现。v1 协议参考工具在 `scripts/`，v2 协议一致性工具在 `skills/agents-md-authoring/contract/v2/`。

## 作为治理依赖（companion contract）

其他 skill 可以把本 skill 作为治理层依赖，在兼容窗口内按发现协议选择 v1 或 v2，而不是硬编码单一 protocol major 或第二份治理清单。v1 legacy artifact 是 `skills/agents-md-authoring/governance-contract.json`，语义与工具链见 `references/governance-contract.md`、`scripts/evaluate_governance_contract.py` 和 v1 test vectors/coverage schema。v2 core artifact 是 `skills/agents-md-authoring/contract/v2/core.json`，语义权威是 `references/governance-contract-v2.md`；迁移与兼容窗口规则见 `references/governance-v1-v2-migration.md`，协议一致性 evaluator、validators 和跨语言 test vectors 同居 `contract/v2/`。v2 coverage 是 consumer 必需互操作格式；v1 coverage 仍属 v1.x 推荐格式。

## 本仓库的自我约束

本仓库自身也按该技能的原则维护：

- 根 `AGENTS.md` 只放稳定约束与文档地图。
- 状态索引、长期基线、未决事项和事故记录在 `docs/PROJECT_STATUS.md`；执行状态、CI/远端等外部可变事实不写“当前值”，需要时现场查询或用 `report_project_status.py` 聚合。
- 决策与批准证据在 `docs/DECISIONS.md`。
- commit message 规范在 `docs/COMMIT_MESSAGES.md`。
- Git 署名、作者身份和远端传输政策在 `docs/GIT_GOVERNANCE.md`。
- CI 触发、质量检查和 checkout 例外在 `docs/CI_CD.md`。
- 版本政策在 `docs/VERSIONING.md`，当前开发目标版本在根 `VERSION`，用户可见变化在 `CHANGELOG.md`。
- skill 安装来源政策在 `docs/DEVELOPMENT.md`：copy 与 link 是语义平等的一等消费方式，安装目标由用户显式选择（D-0012）；本项目自身 runtime link 锚定唯一主 `main` 工作树并随 merge 后同步更新，固定版本使用 copy（D-0017），这不是对其他项目的普遍要求。

## 安装

仓库根目录提供 `install.ps1`（Windows，copy/junction）与 `install.sh`（Unix/macOS，copy/symlink）。默认 copy 安装冻结快照；link 需显式指定，改动即时生效。中文路径受支持。用法见 `docs/DEVELOPMENT.md`。

## 许可证

LGPL-2.1 only，见 [LICENSE](LICENSE)。要点：原样复制须保留版权与许可声明；修改后的衍生版本须以 LGPL-2.1 发布；"only"表示不自动升级到更新版本。复制本仓库脚本/模板进其他项目时，请保留文件头来源与许可说明。
