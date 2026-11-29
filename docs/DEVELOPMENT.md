# DEVELOPMENT

## 环境

- Windows 本机开发；shell 示例使用 bash 风格路径，Windows Python 可正常运行脚本。
- Python：使用系统 `python`；脚本仅依赖标准库。
- 无前端、后端、数据库或包依赖。

## 常用命令

在仓库根目录执行：

```bash
python -m py_compile skill/agents-md-authoring/scripts/*.py
python skill/agents-md-authoring/scripts/check_markdown_links.py . --exclude 'skill/agents-md-authoring/assets/**'
python skill/agents-md-authoring/scripts/check_secrets.py .
python skill/agents-md-authoring/scripts/check_doc_authority.py --root . --registry docs/authority-registry.json
python skill/agents-md-authoring/scripts/check_git_policy.py --repo-root .
python skill/agents-md-authoring/scripts/validate_templates.py
python tests/test_reference_scripts.py
```

检查单条或全部 commit message：

```bash
git log --format=%B -n 1 | python skill/agents-md-authoring/scripts/check_commit_messages.py --stdin
python skill/agents-md-authoring/scripts/check_commit_messages.py --git-range HEAD --repo .
```

`check_agents_mutation.py` 是 AGENTS 约束区 mutation tripwire 参考实现；本仓库 AGENTS.md 已启用分区标记作为示范。`check_git_policy.py` 检查 remote transport、SSH alias、token-in-URL 与 URL rewrite；本仓库 `origin` 已配置为 `git@github-ai:ai-project-hub-sg/agents-md-authoring.git`，因此可检查 SSH alias 与 rewrite，但它不证明 GitHub Actions 已配置。`check_branch_ownership.py` 与 `check_main_pr_gate.py` 是给多分支项目复制的参考实现；本仓库当前未启用多分支并行开发，因此不把它们作为仓库常规门禁。它们的行为验证方式见 [TEST_PLAN](TEST_PLAN.md)。

本仓库 CI policy 见 [CI_CD](CI_CD.md)，可执行配置为 `.github/workflows/quality.yml`。CI 中 `actions/checkout` 使用 D-0008 批准的 CI-only HTTP(S) 例外，因此 git policy 步骤显式传入 `--allow-https-remote origin`；这不改变本机/agent SSH-first 规则。

## 编辑约定

- Markdown 使用 UTF-8，中文正文。
- 模板中的尖括号占位符是待替换内容，不代表最终文档可以保留占位符。
- 检查脚本保持零第三方依赖，除非有明确需求先建 CR。
- 修改 skill 行为时同步更新 `SKILL.md`、相关 reference 和测试/验证说明。

## 本仓库验证边界

- `check_doc_authority.py` 是通用参考实现；本仓库 registry 主要覆盖状态/政策归属，不排除 skill 文档中的教学示例时需按实际扫描结果调整。
- secrets 扫描只做高置信度模式，不能替代专业扫描器。
- 链接检查只验证本地文件存在，不校验 anchor 是否真实存在。

## 安装/使用 skill

当前未提供自动安装器。可将 `skill/agents-md-authoring/` 复制或链接到 agent 的技能目录。若未来提供 install 脚本，必须先补充 Windows PowerShell 与 Unix shell 的测试计划。
