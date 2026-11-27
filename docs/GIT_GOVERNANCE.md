# Git 治理

本文件是作者身份、AI 署名、push/merge 权限和远端操作边界的权威文档。

## 作者身份政策

| 场景 | 允许身份 | 处理方式 |
|---|---|---|
| 本地普通提交 | `notebook <ai-project-hub@outlook.com>` | 提交前检查 author/committer |
| GitHub PR merge commit | 暂无默认允许 | 未来如发生，需用户确认后加入 |
| 其他身份 | 无默认允许 | 暂停并询问用户 |

说明：用户指定使用 “github-ai” 身份。结合既有项目，本仓库将其解释为：GitHub 侧账号/组织 `ai-project-hub-sg`，SSH host 别名 `git@github-ai`，本地提交作者 `notebook <ai-project-hub@outlook.com>`。

本仓库不假设全局 git 身份正确。agent 执行提交时应显式使用：

```bash
git -c user.name=notebook -c user.email=ai-project-hub@outlook.com commit ...
```

如用户另行明确授权，也可以在仓库本地配置该身份；不得修改全局 git 配置。

## AI 署名政策

合法枚举必须原样使用，供 hook/脚本解析：

- `允许保留署名推送`
- `push 前必须剥离署名`
- `每次单独询问`

当前约定：`每次单独询问`

未获用户当次明确同意，不在 commit message 中加入 `Co-Authored-By`、`Generated with`、AI 工具链接、bot 邮箱或表情署名。

## 分支与合并

- 默认分支：`main`。
- 当前阶段：本地初始仓库，尚未配置远端。
- 在未建远端和未获另行授权前，不执行 push、PR、merge 或 release。
- 未来协作建议：禁止直接 push `main`；短期分支 `feat/<short-kebab>`、`fix/<short-kebab>`、`chore/<short-kebab>`；独立 PR squash 合并；合并后清理本地/远端分支。

## push / merge / 发布授权边界

以下操作不随“完成任务”自动授权，必须按当次明确授权执行：

- `git push`
- 创建或合并 PR
- 改写历史、强推
- 删除分支
- 创建 release/tag
- 修改远端仓库设置、分支保护、secrets

## 远端配置核对

| 项目 | 政策 | 当前状态/证据 | 更新时间 |
|---|---|---|---|
| 远端仓库 | 建议 `git@github-ai:ai-project-hub-sg/agents-md-authoring.git` | 未创建/未核验 | 2026-11-27 |
| 默认分支保护 | 未来建议禁止直接 push main，要求 PR 与检查 | 未配置/未核验 | 2026-11-27 |
| required checks | 未来至少包含脚本编译、链接、secrets、commit 检查 | 未配置/未核验 | 2026-11-27 |

## 变更日志

| 日期 | 变化 | 原因/证据 |
|---|---|---|
| 2026-11-27 | 初始记录 | 用户要求使用 github-ai 身份；未授权 push |
