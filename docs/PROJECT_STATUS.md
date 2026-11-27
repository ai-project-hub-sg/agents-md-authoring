# 项目状态登记处

本文件是当前状态、验证结果、批准快照和未决事项的唯一权威来源。`AGENTS.md` 不复制本文件内容。

## 当前快照

| 字段 | 当前值 | 证据/链接 | 更新时间 |
|---|---|---|---|
| 当前阶段 | CR-0001 缺口补齐完成，待用户审核 | [CR-0001](changes/CR-0001.md) | 2026-11-27 |
| 当前目标 | 补齐 gh-token-broker 下午复盘暴露的 open-main-PR、license、审核讲解与分支脚本缺口 | [CR-0001](changes/CR-0001.md) | 2026-11-27 |
| 最近明确批准 | 用户批准 CR-0001 缺口补齐方向 | [DECISIONS](DECISIONS.md) | 2026-11-27 |
| 本地验证状态 | CR-0001 新增脚本编译、reference tests、链接、模板实例化、secrets、authority 检查通过 | 本文件验证快照 | 2026-11-27 |
| CI/远端状态 | 未配置远端；未授权 push | 本文件 | 2026-11-27 |
| 下一审核门 | CR-0001 验证完成后由用户审核新增分支门禁、license 与审核讲解要求 | 本文件 | 2026-11-27 |

## 未决问题

| ID | 问题 | 阻塞什么 | 提议处理 | 状态 |
|---|---|---|---|---|
| Q-0001 | 仓库最终名称是否接受 `agents-md-authoring` | 远端命名、对外引用 | 用户审核后确认或改名 | open |
| Q-0002 | 是否创建 GitHub 远端 `ai-project-hub-sg/agents-md-authoring` 并 push | 远端发布 | 另行明确授权后执行 push 前检查 | open |
| Q-0003 | 是否提供自动 install.ps1/install.sh | skill 安装便利性 | 首版审核后决定 | open |
| Q-0004 | 本仓库最终选择什么许可证 | 公开发布/第三方复用 | 用户决定是否公开及许可证偏好；当前不擅自选择 | open |

## 验证快照

| 时间 | 命令 | 结果 | 限制/失败原因 |
|---|---|---|---|
| 2026-11-27 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | pass | 无第三方依赖 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'` | pass | assets 模板需在实例化后验证 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/validate_templates.py` | pass | 验证模板实例化后的本地链接 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_secrets.py .` | pass | 高置信度模式，非专业扫描器替代 |
| 2026-11-27 | `python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json` | pass | registry 当前排除 skill 教学示例 |
| 2026-11-27 | commit checker 中文合格样例 / 英文样例 / 空正文样例 / AI 署名样例 | pass | 合格样例通过；英文、空正文、署名样例按预期失败 |
| 2026-11-27 | `python tests/test_reference_scripts.py` | pass | branch ownership 合成仓库、main PR gate 纯函数、version checker 样例共 3 项通过 |
| 2026-11-27 | CR-0001 后完整验证：compile、links、templates、secrets、authority | pass | 未验证真实 GitHub open PR API；纯函数与参数解析已测 |

## 裁剪/不适用项

| 文件/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| UI 粗图/高保真/Demo 三阶段 | 不适用 | 本项目无产品 UI | 若未来提供可视化模板预览/管理界面 |
| 后端/数据库文档 | 不适用 | 无服务端与持久化 | 若未来增加服务化能力 |
| CI/CD | 暂不适用 | 本地首版，未建远端 | 创建远端或多人协作时 |
| 自动安装器 | 暂缓 | 需先确认目标 skill 目录规范 | 用户确认安装目标后 |
| 多分支并行门禁本仓库启用 | 暂不适用 | 当前本地单线初始开发，无并行 feature 分支 | 出现并行 feature/worktree 开发时 |
| LICENSE | 待用户决策 | 是否公开及许可证偏好未知 | 用户确认公开发布和许可证选择后 |
