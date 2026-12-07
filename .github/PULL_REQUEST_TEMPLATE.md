## 内容

<!-- 这个 PR 改了什么、为什么。引用相关 CR/D/issue（如有）。 -->

## 执行追踪

<!-- 必填。写 Tracking issue: #N；或说明用户豁免/小改动不建 issue 的理由和批准证据。实施 PR 默认使用 Refs: #N；Closes 仅限 COLLABORATION 明示的窄例外。 -->

## 验证

<!-- 本地验证命令与结果。未验证说明原因。CI 结果以 GitHub Checks 现场查询为准。 -->

## merge 后我必须完成（责任说明；执行记录写 post-merge closeout comment）

- 看 main 的最新 CI 是否通过；若失败，立即按 incident 处理，不当作完成
- fetch 并将本地 `main` fast-forward 到 `origin/main`；无法 fast-forward 时停止并报告
- 处理 head branch：删除需用户明确授权；保留须写明原因
- 核对 execution tracking；若为最终阶段，post-merge CI 绿后先写 closeout comment 再手工 close issue，且各阶段 comment 已按要求补齐
- 不把 CI、PR、issue、分支或 worktree 等外部实时状态写回 PROJECT_STATUS

这些不是 PR 创建时可完成的 acceptance checkbox；不要 merge 后编辑 PR body 补勾。merge 后在当次 PR 写一条 `post-merge closeout：` comment 作为唯一执行记录。

<!--
规则权威来源：docs/GIT_GOVERNANCE.md 的 merge 后清场一节；
execution tracking 协议权威来源：docs/COLLABORATION.md。
merge 后不编辑 PR body 补勾；单次执行记录写在 `post-merge closeout：` comment。规则变更不走这个模板，走 CR/决策流程。
-->
