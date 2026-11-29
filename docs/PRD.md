# PRD — agents-md-authoring

## 目标

创建一个可复用 agent skill，帮助项目编写、审计和维护高质量根 `AGENTS.md`，并配套最小文档骨架、模板和检查脚本，减少跨项目反复出现的治理遗漏。

## 用户与场景

主要用户：使用 coding agent 长期维护项目的开发者。

典型场景：

1. 新项目初始化，需要从事实出发生成 AGENTS 和基础文档。
2. 既有项目文档失步，需要审计和重构。
3. 项目多次遗漏 commit 规范、作者身份、AI 署名、分支保护、CI/CD、版本或 secret 边界。
4. 用户希望把一次性对话经验沉淀为可复用 skill。

## 范围

包含：

- `SKILL.md` 行为流程。
- 编写原则、必备文件、常见问题、commit 规范 references。
- 可复制模板。
- 通用检查脚本：commit message、Markdown 链接、文档权威 registry、高置信度 secrets。
- 本仓库自身的基础治理文档。

不包含：

- 自动创建远端仓库或 push。
- 自动改写其他六个项目。
- 强制所有项目使用同一重型流程。
- 替代人工审批或代码审查。

## 验收标准

1. skill 能指导 agent 从项目事实出发，而非机械套模板。
2. 模板明确区分稳定规则、状态、决策、政策、配置和结果。
3. commit 规范明确要求中文摘要/正文、英文 type、信息密度和 `验证：` 行。
4. 至少提供可运行的通用检查脚本，并在本仓库验证。
5. 本仓库自身遵守其倡导的结构，作为示范。
6. 本地 git 初始化和提交作者身份符合用户指定的 github-ai/notebook 身份要求。
7. 多分支并行场景必须覆盖 ownership、feature freshness、open-main-PR gate 和 merged branch cleanup，并提供参考实现。
8. 公开/分发项目的 license 决策、UI/POC 可理解审核材料有明确归属。
9. 本地仓库初始化必须要求显式 `user.name`/`user.email`；远端 Git transport 默认 SSH-first，HTTP(S) 例外与 token + HTTPS API 边界有规则和机器检查。

## 非目标

- 不承诺覆盖所有语言/框架的详细开发规范。
- 不把 project-discovery 的 UI 三阶段流程强制套到非 UI 项目。
- 不生成或保存任何秘密值。
