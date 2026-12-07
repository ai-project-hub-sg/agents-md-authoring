# 跨项目协作指南

本文件是跨项目反馈与自我协作的权威说明：其他项目（或本仓库自身）发现问题后，如何通过 GitHub issue/PR 协作。具体执行时的通道、凭据和停止点见 [GITHUB_OPERATIONS](GITHUB_OPERATIONS.md)；本文仍是协作内容质量与身份模型的权威。

## 默认做法：直接开 issue

**不需要先写任何中间文件。** 能开 issue 就直接开，把摘要写进 issue 正文。所谓"反馈摘要"不是额外流程，只是指 issue 正文应该达到的质量：不看原始会话也能看懂。

只有这些情况才需要临时本地摘要：

- 网络/API/token 不可用，暂时开不了 issue；
- 原始会话很乱，需要先整理；
- 内容涉及私密路径、token、内部项目细节，需要先脱敏。

## 什么写什么不写

issue 正文必须自包含、脱敏：

- **写**：来源项目、发生了什么、建议的规则或修改、影响范围。
- **不写**：原始整段对话、私密路径、token、真实凭据。
- 会话链接可以作为辅助证据，但正文不能依赖链接才能看懂——链接可能过期、含隐私、只有特定机器能打开。

## 真实例子

**坏 issue（不可用）：**

```text
标题：gh-token-broker 有个问题
正文：去读一下某天下午那个 Devin 对话，里面说得比较清楚。
```

问题：上游不知道发生了什么、哪个规则失败、要改什么。

**好 issue（可直接开）：**

```text
标题：open-main-PR gate：目标 main 的未合并 PR 应暂停新 feature 工作

来源项目：gh-token-broker
来源背景：一个目标是 main 的 PR 尚未处理时，agent 仍继续修改 feature 分支。
用户指出：如果该 PR 合并后改变需求/治理规则，feature 分支已经在旧基线上返工。

建议规则：任何其他 base 为 main 的 open PR 默认阻塞新的 feature 工作；
当前 feature 自己的 integration PR 除外；base 不是 main 的 PR 忽略。

证据：可附 Devin 会话链接，但正文不依赖该链接。
```

## 边界：issue、直接 PR、还是先 CR

| 情况 | 推荐做法 |
|---|---|
| typo、明显脚本 bug、改动很小 | 可以直接 PR；issue 可选 |
| 不确定是不是上游问题、影响 contract/治理行为 | 先 issue，讨论后决定是否 CR/PR |
| 改 AGENTS 约束区、contract、检查器核心语义 | 必须先 CR/明确批准，不能只靠 issue |
| 涉及 token、私密路径、内部项目细节 | 不发公开 issue；先本地脱敏或走私有渠道 |
| 网络/API 不可用 | 先写临时本地摘要，恢复后整理成 issue |

## 身份模型：同一账号可以自我 issue/PR

- 同一信任边界内的项目复用 GitHub actor `ai-project-hub-sg`（SSH alias `github-ai`），不需要每项目一个账号。
- 同一账号可以直接开 issue、推分支、开 PR、merge PR。
- 区分三层身份：GitHub actor（平台操作者）、SSH alias（本机连接配置）、commit author（commit 署名，各项目自定）。
- **自我 PR 不是独立 review**：它的价值是 diff 边界、CI 触发、checklist 和讨论记录；最终判断责任在人。
- 跨项目引用决策编号时写 `<项目>:D-xxxx`（如 `gh-token-broker:D-0019`），避免与本仓库编号混淆；本仓库 `check_doc_lifecycle.py` 按此约定豁免。

## merge 后清场与进度追踪

规则权威来源是 [GIT_GOVERNANCE](GIT_GOVERNANCE.md) 的 merge 后清场一节；每个 PR 的执行记录在 PR 模板的 checklist 里当场勾选。本文不重复规则内容，只强调协作视角的两个要点：

1. **用链接关键字而不是手工镜像**：PR 正文写 `Refs: #N`（收尾 PR 写 `Closes #N`），GitHub 自动在 issue 页面显示关联 PR 和状态。不要在 issue 里手工维护 PR 进度 checkbox——手工同步必然滞后（实测教训：merge 很久后才补更新，会话中断即失真）。
2. **当场写记录**：merge 的完成态 = main CI 绿 + 清场记录当场写完。先写记录再开下一件工作，不批量补记。

## 中长期方向

如需更细权限和归因（区分哪个项目/agent 做了什么），评估 GitHub App 或 `gh-token-broker` 签发短期最小权限凭据；当前同一信任边界内复用 `ai-project-hub-sg` 是已批准决策（D-0015）。
