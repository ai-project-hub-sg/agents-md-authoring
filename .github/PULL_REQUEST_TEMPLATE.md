## 内容

<!-- 这个 PR 改了什么、为什么。引用相关 issue/CR（如有）。 -->

## 验证

<!-- 本地验证命令与结果。未验证说明原因。 -->

## merge 后我必须完成（执行 merge 的人当场核对，写完才能开下一件工作）

- [ ] 看 main 的最新 CI 是否通过；若失败，立即按 incident 处理，不当作完成
- [ ] 已 fetch 并将本地 `main` fast-forward 到 `origin/main`；无法 fast-forward 时停止并报告
- [ ] 处理 head branch：删除需用户明确授权；保留须写明原因
- [ ] 本 PR 正文已用 `Refs: #N`/`Closes #N` 链接跟踪 issue（PR 状态权威是 PR 对象本身，不在 issue 手工镜像进度）；关闭 issue 或说明为什么还不能关闭
- [ ] 若 PROJECT_STATUS 里有本仓库控制状态需要更新，后续小 PR/提交处理；不在此处补写外部实时状态

<!--
规则权威来源：docs/GIT_GOVERNANCE.md 的 merge 后清场一节。
这里的勾选是"单次执行记录"，规则变更不走这个模板，走 CR/决策流程。
-->
