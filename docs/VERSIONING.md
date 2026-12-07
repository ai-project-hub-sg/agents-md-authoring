# 版本管理与发布控制

本文定义本仓库版本号、开发目标版本、release tag 和发布授权边界。它只建立版本控制基础；**不自动批准或实现自动发布/CD**。

## 1. 事实来源分工

| 事实 | 权威位置 | 说明 |
|---|---|---|
| 版本管理原则与操作流程 | 本文 | 不复制当前版本状态 |
| 当前开发目标版本 | 根目录 `VERSION` | 表示当前 main 正在迈向的目标版本，不代表已经发布 |
| 正式发布事件 | Git tag `vX.Y.Z` | tag 是发布事件；release 时 tag 版本必须与 `VERSION` 一致 |
| 用户可见变化记录 | `CHANGELOG.md` | 只记录已批准的用户可见变化，不替代 release 事件 |
| 实际 CI/发布门禁 | `.github/workflows/` 或实际 CI 配置 | 写了政策不等于已配置 |
| release/专项验证证据 | 对应 release issue/PR/验收材料 | 不在本文或 PROJECT_STATUS 维护易漂移快照 |
| governance contract 接口版本 | `skills/agents-md-authoring/governance-contract.json` 的 `contract_version` | 与本文件管理的项目版本相互独立，不得混用 |

## 2. 版本号规则

1. 使用 Semantic Versioning 2.0.0：`MAJOR.MINOR.PATCH`。
2. pre-1.0 阶段不承诺兼容；1.0 之后是否承诺兼容，由用户在未来 release 决策中明确。
3. 开发中的目标版本使用 prerelease 后缀 `-dev`，例如 `0.1.0-dev`。
4. 可选预发布使用 `-alpha.N`、`-beta.N`、`-rc.N`；`dev` 不得作为正式发布 tag。
5. release tag 使用 `v` 前缀，例如 `v0.1.0`；tag 去前缀后必须与根目录 `VERSION` 完全一致。
6. build metadata 只作为构建元数据注入，不写入 `VERSION`。
7. `governance-contract.json` 的 `contract_version` 独立按 `references/governance-contract.md` 的兼容规则演进；它不占本项目版本号，也不随项目 release tag 变化。

## 3. 开发/发布流程

### 日常开发

1. `VERSION` 记录当前开发目标版本。
2. 普通 feature/fix/chore PR 不随意修改 `VERSION`。
3. 只有 release preparation 或用户明确要求的版本节奏调整可以修改 `VERSION`。
4. CI 必须校验 `VERSION` 是合法 SemVer；tag CI 还必须校验 tag 与 `VERSION` 一致。
5. 已批准的用户可见变化记入 `CHANGELOG.md` 的 Unreleased/对应版本小节；内部文档维护、纯治理记录同步不逐条写成 release notes。

### Release preparation

1. 从最新 `main` 创建短生命周期 release prep 分支。
2. 将 `VERSION` 从 `X.Y.Z-dev` 改成目标 release 版本 `X.Y.Z`，并把 `CHANGELOG.md` Unreleased 内容归入该版本。
3. PR CI 通过后合并进 `main`。
4. `main` CI 通过后，在 merge commit 上创建 annotated tag `vX.Y.Z`——**创建 tag 需当次明确授权**。
5. tag CI 验证版本一致性；只有在这之后才允许进入任何打包/发布流程。
6. 发布后下一个开发周期再把 `VERSION` 调整为下一目标开发版本。

### 不自动授权的内容

- 不启用自动 release、自动 tag、自动上传 artifact 或自动发布 release notes。
- 不引入自动 bump 工具；如需引入必须单独评审供应链和权限边界。
- 不把签名、SBOM、校验和、依赖扫描或 CD 视为已配置。
- tag、release、CD、签名、SBOM 或 artifact 上传均需当次明确授权。

## 4. 检查

```bash
python skills/agents-md-authoring/scripts/check_version.py --repo-root .
```

在 tag 上下文运行时，校验 `v*` tag 与 `VERSION` 一致，并禁止 `-dev` 作为 tag 版本。本仓库 quality CI 已包含该检查，见 [CI_CD](CI_CD.md)。

## 5. 与 runtime 安装来源的关系

本仓库是 `installed_runtime_asset`：skill 内容会被安装/链接到 agent runtime 实时消费。release/tag 的意义之一是提供**稳定安装来源**；安装源政策和例外记录见 [DEVELOPMENT](DEVELOPMENT.md) 的「安装/使用 skill」一节。
