# ARCHITECTURE

## 仓库结构

```text
agents-md-authoring/
├── AGENTS.md                         # 本仓库自身入口与稳定约束
├── README.md                         # 面向人的简介与使用入口
├── .github/workflows/quality.yml     # GitHub Actions quality CI
├── docs/                             # 本仓库治理与项目文档
│   ├── PROJECT_DISCOVERY.md          # 调研证据和共性问题提炼
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT.md
│   ├── TEST_PLAN.md
│   ├── PROJECT_STATUS.md
│   ├── DECISIONS.md
│   ├── GIT_GOVERNANCE.md
│   ├── COMMIT_MESSAGES.md
│   ├── CI_CD.md
│   ├── INFORMATION_AUTHORITY.md
│   ├── authority-registry.json
│   └── changes/                      # 未来 CR
├── tests/                            # reference scripts 行为测试
└── skill/agents-md-authoring/
    ├── SKILL.md                      # agent 可调用的技能正文
    ├── references/                   # 深入原则、清单、复盘、commit 规范
    ├── assets/                       # 可复制模板
    └── scripts/                      # 可复制通用检查脚本
```

## 设计边界

- `SKILL.md` 是行为入口，必须短到可执行；细节在 references。
- `assets/` 是问题清单式模板，不是可直接发布的成品。
- `scripts/` 只提供通用高价值检查，项目复制后必须按实际路径和豁免规则项目化。
- `docs/` 维护本仓库自身治理； skill 内容与仓库治理分离。

## 关键数据流

1. agent 接收“初始化/审计/重构/维护 AGENTS”的任务。
2. 读取项目事实和现有规则。
3. 按 principles 将事实分类。
4. 按 required-files 选择文档骨架。
5. 使用 assets 生成/修改文档。
6. 使用 scripts 做验证。
7. 将状态和验证结果写入目标项目 `PROJECT_STATUS`，不是 AGENTS。

## 技术选择

- Markdown：文档和 skill 主体。
- Python 标准库：检查脚本，避免额外依赖。
- 暂不强制 shell/PowerShell 安装器；用户可手动复制/链接 skill 目录。
