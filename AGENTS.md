# agents-md-authoring 项目操作规则

<!-- CONSTRAINTS:BEGIN -->
> ⚠️ **AI 署名约定**（AI Signature Policy）
> 记录于 2026-11-27。
> 约定：本项目不添加 AI 署名
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **贡献者身份约定**（Author Identity Policy）
> 记录于 2026-11-27。
> 约定：本地提交身份机制为 repo-local git config（取值权威为 git config 本身，本文不复制取值）；本机创作提交的作者应等于本机当前 git config 身份且与本机推送历史身份一致——允许身份名单是项目级合法性认可，不构成在本机使用的许可，同一开发者其他设备身份在本机出现同样属漂移；发现与上述期望不一致的作者时暂停并询问。
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **远端传输约定**（Remote Transport Policy）
> 记录于 2026-11-28。
> 约定：Git clone/fetch/pull/push 默认优先 SSH；HTTP(S) Git remote 仅允许显式记录的例外；PR/API 等非 Git transport 操作如获授权，可使用 token + HTTPS。
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
<!-- CONSTRAINTS:END -->

本文件只保存稳定约束、必读入口和文档地图。长期基线、未决事项、事故记录和外部事实索引统一读写 [PROJECT_STATUS](docs/PROJECT_STATUS.md)；执行状态、验证证据和外部实时事实按事实源查询，不写死在本文。

## 每次任务开始时的最低阅读

1. 先读 [PROJECT_STATUS](docs/PROJECT_STATUS.md)。
2. 再按任务类型读文档地图中的专门文档。
3. 文件存在、自评通过、用户沉默、超时或“看起来合理”都不是用户批准。
4. 只读审查和局部维护不重启项目发现；影响已批准基线时先走变更控制。

## 项目事实

- 目标：沉淀一个可复用 skill，指导项目编写和维护高质量 `AGENTS.md`。
- 类型：agent skill 源仓库，无产品 UI、无数据库、无后端服务。
- 主要产物：`skills/agents-md-authoring/SKILL.md`、references、assets、通用检查脚本。
- 主要用户：使用 Devin/Codex/其他 coding agent 维护项目的开发者。
- 非目标：强制所有项目采用同一技术栈、同一文档数量或同一重型流程。

## 文档地图

| 目的/任务 | 先读 | 修改后记录到哪里 |
|---|---|---|
| 状态索引、未决事项、事故记录 | [PROJECT_STATUS](docs/PROJECT_STATUS.md) | [PROJECT_STATUS](docs/PROJECT_STATUS.md) |
| 已解决问题归档与回溯 | [RESOLVED_QUESTIONS](docs/RESOLVED_QUESTIONS.md) | 问题解决后从 PROJECT_STATUS 迁移到该文件 |
| 项目目标、范围、验收标准 | [PRD](docs/PRD.md) | 批准后实质变化先建 `docs/changes/CR-<id>.md` |
| 调研证据、参考项目分析、共性问题来源 | [PROJECT_DISCOVERY](docs/PROJECT_DISCOVERY.md) | 新证据写入该文件；形成选择后同步 [DECISIONS](docs/DECISIONS.md) |
| 仓库结构、skill 组成、模板和脚本边界 | [ARCHITECTURE](docs/ARCHITECTURE.md) | 结构变化时更新 |
| 开发命令、验证方式、仓库维护流程 | [DEVELOPMENT](docs/DEVELOPMENT.md) | 命令或流程变化时更新；commit/PR/CI 验证证据分别写 commit message、PR body 和 Checks |
| 测试策略与验收测试设计 | [TEST_PLAN](docs/TEST_PLAN.md) | 测试策略变化时更新；失败/事故写 PROJECT_STATUS，例行结果不写流水 |
| 决策、批准证据、替代方案 | [DECISIONS](docs/DECISIONS.md) | 新决策或批准立即更新 |
| AI 署名、作者身份、push 前检查、远端传输与凭据边界 | [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md) | 政策和证据变化时更新 |
| GitHub issue/PR/merge/push/pull/fetch 操作路径与项目身份/凭据使用 | [GITHUB_OPERATIONS](docs/GITHUB_OPERATIONS.md) | 操作路径或凭据边界变化时更新 |
| commit message 规范 | [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md) | 规范变化时更新 |
| CI 触发、质量检查、checkout 例外与 CI/CD 边界 | [CI_CD](docs/CI_CD.md) | workflow 或政策变化时更新；实际运行结果不写回仓库 |
| 跨项目反馈、自我 issue/PR 协作与身份模型 | [COLLABORATION](docs/COLLABORATION.md) | 协作规则变化时更新；单次执行状态不写回仓库 |
| 版本号、tag、release 流程 | [VERSIONING](docs/VERSIONING.md)、`VERSION`、`CHANGELOG.md` | 版本政策变化时更新；用户可见变化记 CHANGELOG |
| 信息权威来源与防止多点失步 | [INFORMATION_AUTHORITY](docs/INFORMATION_AUTHORITY.md)、`docs/authority-registry.json` | 新增事实类型或权威位置变化时同步更新 |
| skill 使用说明与行为约束 | `skills/agents-md-authoring/SKILL.md` | skill 行为变化时更新 |
| companion 机器可读治理契约 | `skills/agents-md-authoring/governance-contract.json`、`references/governance-contract.md` | 治理项/谓词/schema 变化时更新并升级 contract version |
| 编写原则、必备文件、常见问题、commit 与分支门禁规范细节 | `skills/agents-md-authoring/references/` | 原则或经验变化时更新 |
| 可复制模板 | `skills/agents-md-authoring/assets/` | 模板结构变化时更新 |
| 通用检查脚本 | `skills/agents-md-authoring/scripts/` | 检查逻辑变化时同步测试和文档 |

<!-- CONSTRAINTS:BEGIN -->
## 核心不变量

1. `AGENTS.md` 是入口和稳定规则，不是项目日记、状态板、完整开发手册或长篇模板堆砌。
2. 一条事实只有一个权威来源；其他文档引用，不重复维护。
3. 规则尽量机器可检查；不能完全机器化的风险必须明示边界。
4. 不虚构批准、验证结果、运行时角色、CI 状态或命令。
5. 默认使用中文 commit 摘要和正文；type 前缀保持英文机器可读。详细规范见 [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md)。
6. 不提交 token、密钥、凭据、真实私有配置或本机隐私路径。
7. 不擅自 push、merge、发布、改写历史或清理分支；这些操作按当次明确授权执行。
8. `AGENTS*.md` 约束区内任何变更（含新增）都必须被用户明确点名、已批准提案或对应 D/CR 记录覆盖；“修正”“按规范处理”“继续”等模糊指令不构成约束变更授权，必须先展示原约束到新约束的最小 diff 并获确认；guard 脚本自身修改视同约束变更。
9. 外部项目的验证、反馈或配合不得成为本项目决策的阻塞性前置。涉及外部依赖的决策应直接评估对外部的影响，必要时以多分支对比实测为据，评估完成即当次决策；错误决策可经外部 issue 报告和 fix 分支修正，不决策造成的停滞代价比错误决策更高。

## Git 与提交约束

- 默认分支：`main`。
- push 远端需当次明确授权；远端/CI 当前状态必须现场查询 git/GitHub，治理政策见 GIT_GOVERNANCE，查询入口见 PROJECT_STATUS。
- 分支流程、commit/push/merge 权限和身份检查见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
- 提交信息必须符合 [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md)；不得写 `update`、`fix`、`misc` 等无信息量摘要。
- 提交前检查工作区、diff、staged diff、作者身份、AI 署名和敏感信息。
- agent 创建本地仓库时，首次提交前必须让用户显式指定具体 `user.name`/`user.email`；不得静默继承全局身份。
- 设置远端前检查 OpenSSH `Host` alias；无可用 SSH 配置时不得静默 fallback 到 HTTP(S) Git remote。
- 约束区变更必须在 commit 摘要中显式声明，不得藏在无信息量摘要里。
<!-- CONSTRAINTS:END -->

## 编码与验证

- 本仓库主要是 Markdown、Python 脚本和 shell/PowerShell 安装辅助脚本。
- Python 脚本需能用 `python -m py_compile` 编译。
- Markdown 链接和模板占位符检查命令见 [DEVELOPMENT](docs/DEVELOPMENT.md)。
- 未运行不宣称通过；commit 前验证写 commit message，PR 级验证写 PR body，CI 结果以 Checks 现场查询为准。

## 变更控制

对已批准 skill 行为、必备文件清单、commit 规范、检查脚本契约或仓库结构的实质变化，先建立 `docs/changes/CR-<id>.md`；用户明确授权的当次变更可作为批准证据。仅创建 CR 不等于批准。

## Definition of Done 与审核包

每次完成输出一页以内 Review Packet：完成内容和产物入口、验证与置信度、至多三项待决定、风险/未完成事项、当前审核门与下一步。审核门处暂停，不自行进入下一阶段。
