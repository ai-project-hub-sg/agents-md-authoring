## 内容

<!-- 这个 PR 改了什么、为什么。引用相关 CR/D/issue（如有）。 -->

## 执行追踪

<!-- 必填。写 Tracking issue: #N；或说明用户豁免/小改动不建 issue 的理由和批准证据。实施 PR 默认使用 Refs: #N；Closes 仅限 COLLABORATION 明示的窄例外。 -->

## 验证

<!-- 本地验证命令与结果。未验证说明原因。CI 结果以 GitHub Checks 现场查询为准。 -->

## merge 后我必须完成（执行 merge 的人当场核对，写完才能开下一件工作）

- [ ] 看 main 的最新 CI 是否通过；若失败，立即按 incident 处理，不当作完成
- [ ] 已 fetch 并将本地 `main` fast-forward 到 `origin/main`；无法 fast-forward 时停止并报告
- [ ] 处理 head branch：删除需用户明确授权；保留须写明原因
- [ ] 已核对 execution tracking：`Refs: #N` 链接正确；若为最终阶段，post-merge CI 绿后将先写 closeout comment 再手工 close issue，且各阶段 comment 已按要求补齐
- [ ] 未把 CI、PR、issue、分支或 worktree 等外部实时状态写回 PROJECT_STATUS；如需更新长期基线/未决问题/事故记录，按变更控制另行处理

<!--
规则权威来源：docs/GIT_GOVERNANCE.md 的 merge 后清场一节；
execution tracking 协议权威来源：docs/COLLABORATION.md。
这里的勾选是"单次执行记录"，规则变更不走这个模板，走 CR/决策流程。
-->
