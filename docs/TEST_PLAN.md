# TEST_PLAN

## 测试目标

验证本仓库作为 skill 源仓库是否满足：

1. 文档链接有效。
2. Python 检查脚本可编译、可运行。
3. commit message 检查器能识别合格/不合格样例。
4. secrets 扫描不明显误报本仓库教学示例。
5. authority registry 能作为示例运行。

## 测试矩阵

| 编号 | 场景 | 方法 | 期望 |
|---|---|---|---|
| T-001 | Python 语法 | `python -m py_compile skill/agents-md-authoring/scripts/*.py` | 全部编译通过 |
| T-002 | Markdown 链接 | 运行 `check_markdown_links.py .` | 无缺失本地链接 |
| T-003 | 高置信度 secrets | 运行 `check_secrets.py .` | 无真实秘密检出；教学示例不触发 |
| T-004 | authority registry | 运行 `check_doc_authority.py` | registry 中权威文档存在，扫描规则可执行 |
| T-005 | 合格 commit 样例 | stdin 输入中文摘要、正文、验证行 | 检查通过 |
| T-006 | 空正文 commit 样例 | stdin 输入仅首行 | 检查失败并提示正文为空 |
| T-007 | 缺验证行 commit 样例 | stdin 输入正文但无 `验证：` | 检查失败并提示缺验证 |
| T-008 | AI 署名样例 | stdin 输入 Co-Authored-By AI | 默认失败；显式 allow 后通过署名项 |
| T-009 | git range 检查 | `python skill/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .` | 能枚举提交并逐条检查，不把 format 参数误当 revision |

## 验收边界

- 不要求在当前阶段测试所有目标项目；通用脚本只是参考实现。
- 不验证远端 GitHub 状态，因为当前未授权创建或配置远端。
- Markdown anchor 不在当前链接检查范围内，后续可增强。

## 结果记录

实际执行结果写 [PROJECT_STATUS](PROJECT_STATUS.md) 的验证快照，不在本文件维护运行日志。
