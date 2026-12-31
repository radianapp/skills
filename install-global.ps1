# Install this skill repository globally on Windows.
[CmdletBinding()]
param(
    [ValidateSet("agents", "claude", "codex", "gemini", "antigravity", "antigravity-cli", "opencode", "copilot", "cursor")]
    [string[]]$Targets = @("agents", "claude", "codex", "gemini", "antigravity", "antigravity-cli", "opencode", "copilot", "cursor"),

    [bool]$IncludeVendor = $true,
    [bool]$Prune = $true,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path $PSScriptRoot).Path

# Make the repository discoverable to AI agents and other processes.
[Environment]::SetEnvironmentVariable("SKILLS_HOME", $repo, "User")
$env:SKILLS_HOME = $repo

$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$pathEntries = @($userPath -split ";" | Where-Object { $_ })
if ($pathEntries -notcontains $repo) {
    $newUserPath = (($pathEntries + $repo) -join ";")
    [Environment]::SetEnvironmentVariable("Path", $newUserPath, "User")
}
$env:Path = "$repo;$env:Path"

Write-Host "Repository : $repo"
Write-Host "SKILLS_HOME: $repo"
Write-Host "CLI Command: skills (skills.ps1 / skills.cmd)"
Write-Host "Targets    : $($Targets -join ', ')"

$python = Get-Command python -ErrorAction SilentlyContinue
$pythonPrefix = @()
if ($python) {
    $pythonCommand = $python.Source
} else {
    $python = Get-Command py -ErrorAction SilentlyContinue
    if (-not $python) {
        throw "Python 3 tidak ditemukan. Pasang Python 3 atau pastikan python/py ada di PATH."
    }
    $pythonCommand = $python.Source
    $pythonPrefix = @("-3")
}

$installer = Join-Path $repo "scripts\install_skills.py"
$arguments = @($installer, "--target") + $Targets + @("--scope", "user", "--mode", "copy")
if ($IncludeVendor) {
    $arguments += "--include-vendor"
}
if ($Prune) {
    $arguments += "--prune"
}
if ($DryRun) {
    $arguments += "--dry-run"
}

Write-Host "`nMenjalankan installer skill..."
$invocationArguments = $pythonPrefix + $arguments
& $pythonCommand @invocationArguments
if ($LASTEXITCODE -ne 0) {
    throw "Instalasi skill gagal dengan exit code $LASTEXITCODE."
}

Write-Host "`nCatatan:"
Write-Host "- Perintah CLI global yang disarankan: skills --help (konsisten dengan Linux/macOS; skill.ps1/skill.cmd tetap dipertahankan untuk kompatibilitas)."
Write-Host "- Claude Desktop/claude.ai tidak memakai folder ini; skill perlu diunggah sebagai ZIP."
Write-Host "- Buka terminal baru agar perubahan PATH/SKILLS_HOME diterima aplikasi lain."
