# <项目名称> 项目操作规则

<!-- CONSTRAINTS:BEGIN -->
> ⚠️ **AI 署名约定**（AI Signature Policy）：<允许保留署名推送 | push 前必须剥离署名 | 每次单独询问 | 待确认>。
> 详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **贡献者身份约定**（Author Identity Policy）
> 约定：每次单独询问
> 本地提交身份机制为 <repo-local git config/逐提交显式传入/其他批准机制>；身份取值以所选机制的生效来源现场查询为准（repo-local git config 时即 git config 本身），本文不复制取值。允许身份名单（如有）是项目级合法性认可，其权威位置、变更流程和漂移确认记录见项目治理文档；发现名单外作者或与本机上次 push 作者基线不一致时暂停并询问。roster 合法性不构成设备绑定或作者认证。
> 详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **远端传输约定**（Remote Transport Policy）：Git clone/fetch/pull/push 默认优先 SSH；HTTP(S) Git remote 仅允许显式记录的例外；PR/API 等非 Git transport 操作如获授权，可使用 token + HTTPS。
> 详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
<!-- CONSTRAINTS:END -->

本文件只保存稳定约束、必读入口和文档地图。长期基线、未决事项、事故记录和外部事实索引统一读写 [PROJECT_STATUS](docs/PROJECT_STATUS.md)；执行状态、验证证据和外部实时事实按事实源查询，不写死在本文。

## 每次任务开始时的最低阅读

1. 先读 [PROJECT_STATUS](docs/PROJECT_STATUS.md)。
2. 再按任务类型读文档地图中的专门文档。
3. 文件存在、自评通过、用户沉默、超时或“看起来合理”都不是用户批准。
4. 只读审查和局部维护不重启项目发现；影响已批准基线时先走变更控制。

## 项目事实

- 目标：<项目目标，来自 PRD/发现证据>
- 用户/使用场景：<主要用户与场景>
- 非目标：<明确不做什么>
- 类型：<产品 UI / CLI / library / skill / service / documentation>
- 许可证/分发形态：<LICENSE 或暂不公开；未知写待确认>
- 技术形态：<语言、框架、数据库、部署形态；未知写待确认>
- 关键目录：<目录与职责>

## 文档地图

| 目的/任务 | 先读 | 修改后记录到哪里 |
|---|---|---|
| 状态索引、未决事项、事故记录 | [PROJECT_STATUS](docs/PROJECT_STATUS.md) | [PROJECT_STATUS](docs/PROJECT_STATUS.md) |
| 项目目标、范围、验收标准 | [PRD](docs/PRD.md) | 批准后实质变化先建 `docs/changes/CR-<id>.md` |
| 调研证据、初始化事实 | [PROJECT_DISCOVERY](docs/PROJECT_DISCOVERY.md) | 新证据写入该文件；形成选择后同步 [DECISIONS](docs/DECISIONS.md) |
| 架构、模块边界、数据流 | [ARCHITECTURE](docs/ARCHITECTURE.md) | 结构变化时更新 |
| 开发命令、环境、维护流程 | [DEVELOPMENT](docs/DEVELOPMENT.md) | 命令或流程变化时更新；commit/PR/CI 验证证据分别写 commit message、PR body 和 Checks |
| 测试策略与验收设计 | [TEST_PLAN](docs/TEST_PLAN.md) | 测试策略变化时更新；失败/事故写 PROJECT_STATUS，例行结果不写流水 |
| 决策、批准证据、替代方案 | [DECISIONS](docs/DECISIONS.md) | 新决策或批准立即更新 |
| AI 署名、作者身份、push/merge 权限、远端传输与凭据边界 | [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md) | 政策和证据变化时更新 |
| commit message 规范 | [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md) | 规范变化时更新 |
| <可选：领域规则> | `docs/agent-rules/<domain>.md` | 领域约束/经验沉淀变化时更新；上升为全局约束需用户批准 |
| <可选：CI/CD> | [CI_CD](docs/CI_CD.md) | CI 政策变化时更新；实际配置证据写 STATUS/DECISIONS |
| <可选：多分支并行> | [BRANCHING](docs/BRANCHING.md)、`docs/branch-ownership.json` | ownership、integration queue、freshness、open-main-PR gate 变化时更新 |
| <可选：版本/发布> | [VERSIONING](docs/VERSIONING.md)、`VERSION` | 版本策略变化时更新；release 证据写对应 release issue/PR/验收材料 |
| <可选：安全> | [THREAT_MODEL](docs/THREAT_MODEL.md) | 资产/边界/敏感数据处理变化时更新 |

<!-- CONSTRAINTS:BEGIN -->
## 核心不变量

1. `AGENTS.md` 是入口和稳定规则，不是项目日记、状态板或完整开发手册。
2. 一条事实只有一个权威来源；其他文档引用，不重复维护。
3. 不虚构批准、验证结果、运行时角色、CI 状态或命令。
4. 不提交 token、密钥、凭据、真实私有配置或本机隐私路径。
5. 不擅自 push、merge、发布、改写历史或清理分支；这些操作按当次明确授权执行。
6. 多分支并行时必须遵守 BRANCHING 中的 ownership、feature freshness、open-main-PR gate 和 merged branch cleanup。
7. `AGENTS*.md` 约束区内的任何变更都必须被用户明确点名、已批准提案或对应 D/CR 记录覆盖；“修正”“按规范处理”“继续”等模糊指令不构成约束变更授权——必须先展示原约束到新约束的最小 diff 并获确认。
8. 领域规则（`docs/agent-rules/` 或嵌套 `AGENTS.md`）只能收紧，不得豁免、覆盖或弱化本文件约束；新全局约束必须经用户批准的上升提案写入。
9. 外部项目的验证、反馈或配合不得成为本项目决策的阻塞性前置；涉及外部依赖的决策应直接评估影响，评估完成即当次决策——错误决策可经 issue 报告与 fix 分支向前修正，不决策造成的停滞代价通常高于错误决策。
10. <项目特有硬约束，例如数据迁移、UI 审核门、安全红线>

## Git 与提交约束

- 默认分支：<main/实际默认分支>
- 分支策略：<GitHub Flow/项目实际策略；见 BRANCHING 如有>
- 提交语言：摘要和正文默认中文，type 前缀英文机器可读。
- commit message 必须符合 [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md)；不得写 `update`、`fix`、`misc` 等无信息量摘要；约束区变更必须在摘要中显式声明。
- 提交前检查工作区、diff、staged diff、作者身份、AI 署名和敏感信息。
- agent 创建本地仓库时，首次提交前必须让用户显式指定具体 `user.name`/`user.email`；不得静默继承全局身份。
- 设置远端前检查 OpenSSH `Host` alias；无可用 SSH 配置时不得静默 fallback 到 HTTP(S) Git remote。
<!-- CONSTRAINTS:END -->

## 编码与验证

- 格式化、lint、类型检查、测试、启动命令的权威细节见 [DEVELOPMENT](docs/DEVELOPMENT.md)。
- 未运行不宣称通过；commit 前验证写 commit message，PR 级验证写 PR body，CI 结果以 Checks 现场查询为准。
- CI 政策与实际配置分离；不要把“写了政策”当作“远端已配置”。

## 变更控制

对已批准 <页面/流程/API/数据/权限/部署/文档治理/其他基线> 的实质变化，先建立 `docs/changes/CR-<id>.md`；用户明确授权的当次变更可作为批准证据。仅创建 CR 不等于批准。

## Definition of Done 与审核包

每次完成输出一页以内 Review Packet：完成内容和产物入口、验证与置信度、至多三项待决定、风险/未完成事项、当前审核门与下一步。审核门处暂停，不自行进入下一阶段。
