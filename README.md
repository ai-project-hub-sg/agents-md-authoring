# agents-md-authoring

`agents-md-authoring` 是一个 agent skill，用来指导新项目或既有项目编写、重构和长期维护根目录 `AGENTS.md`。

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

把本仓库中的 `skill/agents-md-authoring/` 作为技能目录链接或复制到你的 agent 技能库，然后在需要编写/重构 `AGENTS.md` 时调用：

```text
使用 agents-md-authoring 审计这个项目并重构 AGENTS.md
```

技能正文入口：

```text
skill/agents-md-authoring/SKILL.md
```

推荐先阅读：

1. `skill/agents-md-authoring/references/principles.md`
2. `skill/agents-md-authoring/references/required-files.md`
3. `skill/agents-md-authoring/references/common-pitfalls.md`
4. `skill/agents-md-authoring/references/commit-messages.md`
5. `skill/agents-md-authoring/references/git-identity-and-remote-transport.md`

模板在 `skill/agents-md-authoring/assets/`，通用检查脚本在 `skill/agents-md-authoring/scripts/`；其中包括 commit、文档权威、git remote transport/SSH alias、分支 ownership/freshness 与 open-main-PR gate 等参考实现。

## 本仓库的自我约束

本仓库自身也按该技能的原则维护：

- 根 `AGENTS.md` 只放稳定约束与文档地图。
- 当前状态和未决事项在 `docs/PROJECT_STATUS.md`。
- 决策与批准证据在 `docs/DECISIONS.md`。
- commit message 规范在 `docs/COMMIT_MESSAGES.md`。
- Git 署名、作者身份和远端传输政策在 `docs/GIT_GOVERNANCE.md`。
- CI 触发、质量检查和 checkout 例外在 `docs/CI_CD.md`。

## 许可证

暂未选择正式发布许可证；当前作为本地源代码仓库维护。
