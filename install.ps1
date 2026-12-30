# Orthos Skill & Plugin Installer for Windows PowerShell.
# Usage:
#   .\install.ps1 -Global                  # standalone skill -> ~/.gemini/config/skills/orthos
#   .\install.ps1 -Plugin                  # Antigravity plugin -> ~/.gemini/config/plugins/orthos
#   .\install.ps1 -Project C:\path\to\repo # workspace skill -> <repo>\.agents\skills\orthos
#   .\install.ps1 -Plugin -DryRun          # preview without writing

[CmdletBinding()]
param(
    [switch]$Global,
    [switch]$Plugin,
    [string]$Project,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

$modes = @($Global.IsPresent, $Plugin.IsPresent, [bool]$Project) | Where-Object { $_ }
if ($modes.Count -ne 1) {
    Write-Error "Choose exactly one of: -Global, -Plugin, or -Project <path>"
    exit 2
}

$SrcDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$GeminiRoot = Join-Path $env:USERPROFILE ".gemini\config"

if ($Plugin) {
    $DestDir = Join-Path $GeminiRoot "plugins\orthos"
    $SkillDir = Join-Path $DestDir "skills\orthos"
    $CopyMap = @(
        @{ Src = "plugin.json";                  Dst = (Join-Path $DestDir "plugin.json") },
        @{ Src = "README.md";                    Dst = (Join-Path $DestDir "README.md") },
        @{ Src = "LICENSE";                      Dst = (Join-Path $DestDir "LICENSE") },
        @{ Src = "CHANGELOG.md";                 Dst = (Join-Path $DestDir "CHANGELOG.md") },
        @{ Src = "assets\logo.png";              Dst = (Join-Path $DestDir "assets\logo.png") },
        @{ Src = "assets\thumbnail.png";         Dst = (Join-Path $DestDir "assets\thumbnail.png") },
        @{ Src = "SKILL.md";                     Dst = (Join-Path $SkillDir "SKILL.md") },
        @{ Src = "references\protocols.md";      Dst = (Join-Path $SkillDir "references\protocols.md") },
        @{ Src = "scripts\orthos_audit.py";      Dst = (Join-Path $SkillDir "scripts\orthos_audit.py") },
        @{ Src = "examples\sample-handoff.md";   Dst = (Join-Path $SkillDir "examples\sample-handoff.md") },
        @{ Src = "examples\sample-oracle-test.py"; Dst = (Join-Path $SkillDir "examples\sample-oracle-test.py") }
    )
} else {
    $DestDir = if ($Global) {
        Join-Path $GeminiRoot "skills\orthos"
    } else {
        Join-Path $Project ".agents\skills\orthos"
    }
    $CopyMap = @(
        @{ Src = "SKILL.md";                     Dst = (Join-Path $DestDir "SKILL.md") },
        @{ Src = "README.md";                    Dst = (Join-Path $DestDir "README.md") },
        @{ Src = "LICENSE";                      Dst = (Join-Path $DestDir "LICENSE") },
        @{ Src = "references\protocols.md";      Dst = (Join-Path $DestDir "references\protocols.md") },
        @{ Src = "scripts\orthos_audit.py";      Dst = (Join-Path $DestDir "scripts\orthos_audit.py") },
        @{ Src = "examples\sample-handoff.md";   Dst = (Join-Path $DestDir "examples\sample-handoff.md") },
        @{ Src = "examples\sample-oracle-test.py"; Dst = (Join-Path $DestDir "examples\sample-oracle-test.py") }
    )
}

if ($DryRun) {
    Write-Host "DRY RUN: would install Orthos to: $DestDir"
    foreach ($item in $CopyMap) {
        Write-Host "  - $($item.Src) -> $($item.Dst)"
    }
    exit 0
}

foreach ($item in $CopyMap) {
    $srcPath = Join-Path $SrcDir $item.Src
    if (-not (Test-Path $srcPath)) {
        Write-Warning "Skipping missing source file: $srcPath"
        continue
    }
    $parent = Split-Path -Parent $item.Dst
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
    Copy-Item -Path $srcPath -Destination $item.Dst -Force
}

$auditScript = if ($Plugin) {
    Join-Path $DestDir "skills\orthos\scripts\orthos_audit.py"
} else {
    Join-Path $DestDir "scripts\orthos_audit.py"
}
$skillDoc = if ($Plugin) {
    Join-Path $DestDir "skills\orthos\SKILL.md"
} else {
    Join-Path $DestDir "SKILL.md"
}

Write-Host "Installed Orthos to: $DestDir"
Write-Host "Verify with: python `"$auditScript`" claims `"$skillDoc`""
