# install.ps1 — 把 agents-md-authoring skill 安装到用户指定的技能目录。
#
# 模式（两种语义平等的一等选择，由用户显式决策）：
#   copy（默认）：复制冻结快照；更新需重装；多份安装互不影响，每个项目/runtime
#                 可有自己的版本——适合多项目需要独立 skill 版本。
#   link（显式）：Windows 创建 junction（无需管理员），非 Windows 创建符号链接；
#                 runtime 实时消费源目录当前状态，任何修改（含未提交中间状态）即时生效；
#                 多处安装共享同源，一改全改——适合多 runtime 需要同步修改、活跃开发
#                 需要即时反馈。
#   安装器不评判链接源"应该"是什么；指向哪里是用户的决策。
#
# 路径安全：不假设路径为 ASCII；中文/空格/Unicode 路径为一等输入；
#           全程使用 -LiteralPath 与 .NET API，不经通配符展开。
# 本文件必须以 UTF-8 with BOM 保存：Windows PowerShell 5.1 对无 BOM 文件按系统代码页误读中文。

#Requires -Version 5.1
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    [string]$Source,

    [ValidateSet('copy', 'link')]
    [string]$Mode = 'copy',

    [switch]$Force
)

$ErrorActionPreference = 'Stop'

function Write-Note([string]$Message) {
    Write-Host "==> $Message"
}

function Stop-WithError([string]$Message) {
    Write-Host "错误: $Message" -ForegroundColor Red
    exit 1
}

function Test-ReparsePoint([string]$Path) {
    if (-not [System.IO.Directory]::Exists($Path)) {
        return $false
    }
    $item = Get-Item -LiteralPath $Path -Force
    return [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
}

function Get-LinkTarget([string]$Path) {
    try {
        $item = Get-Item -LiteralPath $Path -Force
        if ($item.Target) {
            return ($item.Target -join ',')
        }
    } catch {
    }
    return '<无法读取>'
}

function Remove-LinkOnly([string]$Path) {
    # 只摘除 junction/symlink 本身，严禁递归：Remove-Item -Recurse 作用于 junction 时
    # 旧版 PowerShell 会顺链接删除源目录内容。[IO.Directory]::Delete 非递归删除链接本身，
    # 若误用于非空真实目录会直接报错而不是删除内容，方向安全。
    if (-not (Test-ReparsePoint $Path)) {
        Stop-WithError "内部安全检查失败：$Path 不是 reparse point，拒绝按链接摘除"
    }
    [System.IO.Directory]::Delete($Path)
}

try {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    if (-not $Source) {
        $Source = Join-Path $scriptDir 'skills/agents-md-authoring'
    }

    if (-not (Test-Path -LiteralPath $Source -PathType Container)) {
        Stop-WithError "源目录不存在: $Source"
    }
    # 解析为完整路径（.NET Unicode 安全）
    $SourceFull = [System.IO.Path]::GetFullPath((Resolve-Path -LiteralPath $Source).ProviderPath)
    if (-not (Test-Path -LiteralPath (Join-Path $SourceFull 'SKILL.md'))) {
        Stop-WithError "源目录缺少 SKILL.md，不像有效 skill 目录: $SourceFull"
    }

    $TargetFull = [System.IO.Path]::GetFullPath($Target)
    if ($TargetFull.StartsWith($SourceFull, [System.StringComparison]::OrdinalIgnoreCase)) {
        Stop-WithError "目标目录位于源目录内部，拒绝操作: $TargetFull"
    }

    Write-Note "模式: $Mode"
    Write-Note "源: $SourceFull"
    Write-Note "目标: $TargetFull"

    $isWindowsOS = [System.Environment]::OSVersion.Platform -eq [System.PlatformID]::Win32NT

    $targetExists = Test-Path -LiteralPath $TargetFull
    $targetIsLink = $targetExists -and (Test-ReparsePoint $TargetFull)
    $targetIsRealDir = $targetExists -and (-not $targetIsLink) -and (Test-Path -LiteralPath $TargetFull -PathType Container)

    if ($targetExists -and (-not $targetIsLink) -and (-not $targetIsRealDir)) {
        Stop-WithError "目标路径已存在且不是目录/链接: $TargetFull；请人工处理"
    }

    if ($targetIsRealDir) {
        $hasContent = @(Get-ChildItem -LiteralPath $TargetFull -Force -ErrorAction SilentlyContinue).Count -gt 0
        if ($hasContent -and (-not $Force)) {
            Stop-WithError "目标目录已存在且非空: $TargetFull。默认拒绝覆盖；确认后用 -Force（会先备份原目录）"
        }
    }

    $parent = Split-Path -Parent $TargetFull
    if ($parent -and (-not (Test-Path -LiteralPath $parent))) {
        if ($PSCmdlet.ShouldProcess($parent, '创建父目录')) {
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
        }
    }

    if ($targetIsLink) {
        $linkTarget = Get-LinkTarget $TargetFull
        Write-Note "摘除已有链接: $TargetFull（原指向: $linkTarget；只摘链接不动目标内容）"
        if ($PSCmdlet.ShouldProcess($TargetFull, '摘除链接（非递归）')) {
            Remove-LinkOnly $TargetFull
        }
    }

    $timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $backup = "$TargetFull.backup-$timestamp"
    if ($targetIsRealDir) {
        Write-Note "备份已有目录: $TargetFull -> $backup"
        if ($PSCmdlet.ShouldProcess($TargetFull, "备份到 $backup")) {
            Move-Item -LiteralPath $TargetFull -Destination $backup
        }
    }

    if ($Mode -eq 'copy') {
        $tmpCopy = "$TargetFull.tmp-$timestamp"
        Write-Note "复制冻结快照到临时目录: $tmpCopy"
        if ($PSCmdlet.ShouldProcess($TargetFull, '复制安装')) {
            New-Item -ItemType Directory -Path $tmpCopy -Force | Out-Null
            # 逐项 LiteralPath 复制，不经通配符展开；中文/空格/括号路径均安全
            Get-ChildItem -LiteralPath $SourceFull -Force | ForEach-Object {
                Copy-Item -LiteralPath $_.FullName -Destination $tmpCopy -Recurse -Force
            }
            Move-Item -LiteralPath $tmpCopy -Destination $TargetFull
        }
    } else {
        Write-Note "创建链接: $TargetFull -> $SourceFull"
        if ($PSCmdlet.ShouldProcess($TargetFull, "链接到 $SourceFull")) {
            if ($isWindowsOS) {
                try {
                    New-Item -ItemType Junction -Path $TargetFull -Value $SourceFull -ErrorAction Stop | Out-Null
                } catch {
                    # 回退 cmd mklink /J（目录 junction 无需管理员权限）
                    $null = cmd /c mklink /J "$TargetFull" "$SourceFull" 2>&1
                }
            } else {
                New-Item -ItemType SymbolicLink -Path $TargetFull -Value $SourceFull | Out-Null
            }
        }
    }

    if (-not $WhatIfPreference) {
        $skillFile = Join-Path $TargetFull 'SKILL.md'
        if (Test-Path -LiteralPath $skillFile) {
            Write-Note "安装完成并验证通过: $skillFile 可读取"
            if (Test-Path -LiteralPath $backup -ErrorAction SilentlyContinue) {
                Write-Note "原目录备份保留在: $backup（确认无误后可自行删除）"
            }
        } else {
            Stop-WithError "安装后验证失败: $skillFile 不可读取"
        }
    } else {
        Write-Note "WhatIf 完成，未写盘"
    }
} catch {
    Write-Host "错误: 安装失败——$($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
