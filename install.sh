#!/usr/bin/env bash
# install.sh — 把 agents-md-authoring skill 安装到用户指定的技能目录。
#
# 模式（两种语义平等的一等选择，由用户显式决策）：
#   copy（默认）：复制冻结快照；更新需重装；多份安装互不影响，每个项目/runtime
#                 可有自己的版本——适合多项目需要独立 skill 版本。
#   link（显式）：创建符号链接；runtime 实时消费源目录当前状态，任何修改（含未提交
#                 中间状态）即时生效；多处安装共享同源，一改全改——适合多 runtime
#                 需要同步修改、活跃开发需要即时反馈。
#   安装器不评判链接源"应该"是什么；指向哪里是用户的决策。
#
# 路径安全：不假设路径为 ASCII；中文/空格/Unicode 路径为一等输入。
# Windows 用户优先使用 install.ps1（junction 无需管理员）；本脚本主要用于 Unix/macOS。

set -euo pipefail

usage() {
    cat <<'EOF'
用法: install.sh --target <技能目录> [--source <skill 源目录>] [--mode copy|link] [--force] [--dry-run]

  --target   必填。安装目标，例如 ~/.claude/skills/agents-md-authoring
  --source   可选。skill 源目录，默认取脚本所在仓库的 skills/agents-md-authoring
  --mode     copy（默认，冻结快照）或 link（符号链接，即时生效，需显式指定）
  --force    目标已存在非空目录时允许覆盖（先备份为带时间戳的旁路目录）
  --dry-run  只打印将执行的操作，不写盘
EOF
}

die() {
    echo "错误: $1" >&2
    exit 1
}

note() {
    echo "==> $1"
}

TARGET=""
SOURCE=""
MODE="copy"
FORCE=0
DRYRUN=0

while [ $# -gt 0 ]; do
    case "$1" in
        --target) TARGET="${2:-}"; shift 2 ;;
        --source) SOURCE="${2:-}"; shift 2 ;;
        --mode) MODE="${2:-}"; shift 2 ;;
        --force) FORCE=1; shift ;;
        --dry-run) DRYRUN=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) die "未知参数: $1（用 --help 查看用法）" ;;
    esac
done

[ -n "$TARGET" ] || die "必须显式指定 --target；安装器不猜测 runtime 位置"
[ "$MODE" = "copy" ] || [ "$MODE" = "link" ] || die "--mode 只支持 copy 或 link，实际为: $MODE"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -z "$SOURCE" ]; then
    SOURCE="$SCRIPT_DIR/skills/agents-md-authoring"
fi

[ -d "$SOURCE" ] || die "源目录不存在: $SOURCE"
[ -f "$SOURCE/SKILL.md" ] || die "源目录缺少 SKILL.md，不像有效 skill 目录: $SOURCE"

# 解析为绝对物理路径（Unicode 安全；cd -P 解析符号链接）
SOURCE_ABS="$(cd "$SOURCE" && pwd -P)"
TARGET_PARENT="$(dirname "$TARGET")"
TARGET_BASE="$(basename "$TARGET")"

# 防止嵌套自杀：目标不能在源内部，源也不能在目标内部
case "$TARGET" in
    "$SOURCE_ABS"/*) die "目标目录位于源目录内部，拒绝操作: $TARGET" ;;
esac

run() {
    if [ "$DRYRUN" -eq 1 ]; then
        echo "[dry-run] $*"
    else
        "$@"
    fi
}

note "模式: $MODE"
note "源: $SOURCE_ABS"
note "目标: $TARGET"

# 检查目标现状
TARGET_IS_LINK=0
TARGET_IS_DIR=0
TARGET_EXISTS=0
if [ -L "$TARGET" ]; then
    TARGET_IS_LINK=1
    TARGET_EXISTS=1
elif [ -d "$TARGET" ]; then
    TARGET_IS_DIR=1
    TARGET_EXISTS=1
elif [ -e "$TARGET" ]; then
    die "目标路径已存在且不是目录/链接: $TARGET；请人工处理"
fi

if [ "$TARGET_IS_DIR" -eq 1 ] && [ "$FORCE" -ne 1 ]; then
    if [ -n "$(ls -A "$TARGET" 2>/dev/null)" ]; then
        die "目标目录已存在且非空: $TARGET。默认拒绝覆盖；确认后用 --force（会先备份原目录）"
    fi
fi

if [ "$DRYRUN" -eq 1 ]; then
    echo "[dry-run] 将创建父目录: $TARGET_PARENT"
else
    mkdir -p "$TARGET_PARENT"
fi

# 摘除已存在的链接：只删链接本身，绝不递归（rm 不带斜杠作用于符号链接时只删链接）
if [ "$TARGET_IS_LINK" -eq 1 ]; then
    LINK_TARGET="$(readlink "$TARGET" || echo '<无法读取>')"
    note "摘除已有链接: $TARGET（原指向: $LINK_TARGET；只删链接不动目标内容）"
    if [ "$DRYRUN" -eq 1 ]; then
        echo "[dry-run] rm -- $TARGET"
    else
        rm -- "$TARGET"
    fi
fi

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="${TARGET}.backup-${TIMESTAMP}"
if [ "$TARGET_IS_DIR" -eq 1 ] && [ -e "$TARGET" ]; then
    note "备份已有目录: $TARGET -> $BACKUP"
    run mv -- "$TARGET" "$BACKUP"
fi

if [ "$MODE" = "copy" ]; then
    TMP_COPY="${TARGET}.tmp-${TIMESTAMP}"
    note "复制冻结快照到临时目录: $TMP_COPY"
    if [ "$DRYRUN" -eq 1 ]; then
        echo "[dry-run] mkdir + cp -R 源内容 -> $TMP_COPY; mv -> $TARGET"
    else
        mkdir -p "$TMP_COPY"
        cp -R "$SOURCE_ABS/." "$TMP_COPY/"
        mv -- "$TMP_COPY" "$TARGET"
    fi
else
    note "创建符号链接: $TARGET -> $SOURCE_ABS"
    if [ "$DRYRUN" -eq 1 ]; then
        echo "[dry-run] ln -s $SOURCE_ABS $TARGET"
    else
        ln -s "$SOURCE_ABS" "$TARGET"
    fi
fi

# 验证
if [ "$DRYRUN" -eq 1 ]; then
    note "dry-run 完成，未写盘"
else
    if [ -f "$TARGET/SKILL.md" ]; then
        note "安装完成并验证通过: $TARGET/SKILL.md 可读取"
        if [ "$MODE" = "copy" ] && [ -n "${BACKUP:-}" ] && [ -e "${BACKUP:-}" ]; then
            note "原目录备份保留在: $BACKUP（确认无误后可自行删除）"
        fi
    else
        die "安装后验证失败: $TARGET/SKILL.md 不可读取"
    fi
fi
