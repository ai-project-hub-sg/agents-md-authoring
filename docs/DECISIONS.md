# 决策与批准记录

## 决策记录

### D-0001：创建 agents-md-authoring 作为独立 skill 源仓库

- 日期：2026-11-27
- 状态：approved
- 决定：在 `E:\github\agents-md-authoring` 建立本地 git 仓库，仓库与 skill 同名。
- 背景/问题：用户要求把六个项目中反复出现的 AGENTS.md 治理经验沉淀成可复用技能。
- 替代方案：写入既有 project-discovery skill；或只做一篇文档。前者会扩大既有 skill 范围，后者缺少可执行流程和模板。
- 批准证据：用户明确要求“在 E:\github 起一个 git 仓库来做这个项目”。
- 影响：形成独立仓库和文档治理体系。
- 回滚/变更条件：用户不接受名称或仓库形态时，可改名或迁移。

### D-0002：commit message 默认中文摘要和中文正文，type 保持英文

- 日期：2026-11-27
- 状态：approved
- 决定：本仓库和 skill 推荐规范采用中文摘要/正文、英文 type、必填 `验证：` 行。
- 背景/问题：用户指出现有 commit 描述信息过少、缺少规范，并要求后续 commit 使用中文。
- 替代方案：全英文 Conventional Commits；但不符合用户中文回看需求。全中文 type 不利于工具解析。
- 批准证据：用户明确要求“后续的commit提交使用中文，添加约束”。
- 影响：`COMMIT_MESSAGES`、检查脚本、模板均以该决策为默认。
- 回滚/变更条件：用户明确要求兼容其他语言或项目另有规范。

### D-0003：首版不提供自动安装器

- 日期：2026-11-27
- 状态：proposed
- 决定：首版只提供 skill 源目录与手动复制/链接说明，暂缓 install.ps1/install.sh。
- 背景/问题：自动安装器涉及目标目录规范、Windows junction、PowerShell 5.1 编码和覆盖策略，需单独设计验证。
- 替代方案：复制 author/ai-signature-guard 的安装模式；但当前授权范围主要是 AGENTS 编写指导 skill。
- 批准证据：无，待用户确认。
- 影响：安装便利性较低，但首版范围更可控。
- 回滚/变更条件：用户要求安装器或目标目录明确后立即补齐。


### D-0004：将 gh-token-broker 下午复盘暴露的缺口纳入 skill 基线

- 日期：2026-11-27
- 状态：approved
- 决定：按 CR-0001 补充 open-main-PR gate、feature freshness、分支 ownership 参考实现、license 条件必备项和可理解审核材料要求。
- 背景/问题：首版只覆盖分支治理原则，未覆盖“存在目标 main 的未合并 PR 时 feature 继续开发”这一实际击穿场景；license 和审核讲解材料也缺少明确归属。
- 替代方案：只在 common-pitfalls 追加提醒。该方案无法提供模板和机器检查，仍会在后续项目重复遗漏。
- 批准证据：用户阅读覆盖性审计后回复“确认”。
- 影响：新增 reference、模板、检查脚本和本仓库治理记录；skill 行为范围扩大但仍是条件适用。
- 回滚/变更条件：如发现 open-main-PR gate 对某类项目过度保守，可为用户显式批准的例外建立分类，但默认不按 PR 内容自行豁免。

### D-0005：采用窄范围 AGENTS 约束 mutation guard 替代泛化 control-plane 审核

- 日期：2026-11-27
- 状态：approved
- 决定：人工审核面收敛为 `AGENTS*.md` 约束区；约束区任何变更（含新增）需明确点名/批准提案/最小 diff 确认；新约束只能经用户批准的上升提案写入；领域分层默认采用 `docs/agent-rules/`，嵌套 AGENTS.md 仅作双条件回退；以 `check_agents_mutation.py` 作为 tripwire。
- 背景/问题：gh-token-broker 发生 agent 误读"修正"静默重写 AGENTS.md 既有约定事件；此前 agent 还曾把自选保守默认固化为用户政策。最初的泛化 control-plane 审核方案被用户否决——审核面超过人的注意力等于没有审核。
- 替代方案：泛化 control-plane 文件清单 + 全量 DECISIONS 证据要求（被否决）；纯口头规则无 tripwire（无法防止静默修改）。
- 批准证据：用户提出"只审 AGENTS.md、沉淀上升、领域分层"三方向后回复"确认"；领域分层采用 `docs/agent-rules/` 而非嵌套 AGENTS.md 的合并模型经用户确认。
- 影响：新增 reference、模板、guard 脚本与测试；本仓库自身 AGENTS.md 同步启用分区标记作为示范。
- 回滚/变更条件：若 tripwire 误报率过高，可收窄到"仅删除/改写行算 mutation"，但约束区新增的放宽类条款风险需在 DECISIONS 中显式记录。

## 人工批准记录

| 批准对象 | 批准范围 | 批准人/来源 | 日期 | 证据 | 备注 |
|---|---|---|---|---|---|
| 项目创建方向 | 在 `E:\github` 创建仓库并使用 github-ai 身份 | 用户 | 2026-11-27 | 本轮初始请求 | 未包含远端创建/push 授权 |
| commit 中文约束 | 后续提交使用中文并添加规范 | 用户 | 2026-11-27 | 本轮追加要求 | 已落实为 D-0002 |
| CR-0001 缺口补齐 | open-main-PR、license、review guide、分支脚本纳入 skill | 用户 | 2026-11-27 | 用户回复“确认” | 已落实为 D-0004 |
| CR-0002 窄范围 mutation guard | 约束区 mutation 授权、沉淀上升、agent-rules 分层纳入 skill | 用户 | 2026-11-27 | 用户提出三方向并回复"确认" | 已落实为 D-0005；否决泛化 control-plane 审核 |
