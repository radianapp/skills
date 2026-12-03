<#
.SYNOPSIS
  Menyelesaikan sisa backlog skill: eval + summarize, naikkan draft ke active, bersihkan berkas usang,
  gabungkan changelog pending, lalu sync.

.DESCRIPTION
  Jalankan dari mana saja; skrip berpindah ke root repo (satu tingkat di atas scripts/).
  Tiap langkah bisa dijalankan sendiri dengan -Step. Tanpa -Yes, setiap langkah yang mengubah berkas
  atau memakai model berbayar meminta konfirmasi. Dengan -DryRun tidak ada yang dijalankan atau diubah.

  Langkah (urutan -Step All):
    Eval       skill eval <nama> -y, lalu skill summarize <nama> -y bila eval lulus (exit code 0).
               Hasil per skill disimpan di local\backlog-eval.json. Baca juga skills\<nama>\evals\last-run.md.
    Promote    status: draft menjadi status: active, hanya untuk skill BARU yang lulus eval.
    Cleanup    hapus skills\stack-minio, docs\changelog-pending\stack-minio.md, dan env.fixture lama di stack-django.
    Changelog  gabungkan docs\changelog-pending\*.md ke CHANGELOG.md sebagai versi baru, naikkan VERSION,
               pindahkan berkas yang sudah digabung ke local\changelog-merged\<versi>\.
    Sync       skill sync -y (build, cek, preflight, install).

.EXAMPLE
  .\scripts\backlog-finish.ps1 -DryRun
  .\scripts\backlog-finish.ps1 -Step Eval -Group New
  .\scripts\backlog-finish.ps1 -Step Eval -Skills ops-ci-cd,stack-docker -Full
  .\scripts\backlog-finish.ps1 -Step Promote
  .\scripts\backlog-finish.ps1 -Step Cleanup,Changelog,Sync
  .\scripts\backlog-finish.ps1 -Step All -Group All -Yes

  Bila diblokir execution policy:
  powershell -ExecutionPolicy Bypass -File .\scripts\backlog-finish.ps1 -DryRun
#>
[CmdletBinding()]
param(
    [ValidateSet('All', 'Eval', 'Promote', 'Cleanup', 'Changelog', 'Sync')]
    [string[]]$Step = @('All'),
    [ValidateSet('New', 'Changed', 'Earlier', 'All')]
    [string]$Group = 'New',
    [string[]]$Skills,
    [switch]$Full,
    [string]$Version,
    [switch]$Yes,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

# ---- Daftar skill ---------------------------------------------------------------------------
$NewSkills = @(
    'agent-handoff', 'meta-package-runner', 'sec-threat-model', 'ops-runbook',
    'meta-project-bootstrap', 'dev-git-workflow', 'dev-debugging', 'dev-code-review', 'qa-test-strategy', 'ops-ci-cd',
    'ops-observability', 'arch-db-design', 'stack-docker', 'stack-python-tooling'
)
$ChangedSkills = @(
    'agent-ask-human', 'tool-context7', 'tool-figcraft',
    'tool-rakit', 'tool-rakit-ask-human', 'tool-rakit-claim-ticket', 'tool-rakit-new-task', 'tool-rakit-release',
    'tool-rakit-status', 'tool-rakit-sync-progress', 'tool-rakit-uat', 'tool-rakit-verify'
)
$EarlierSkills = @(
    'stack-object-storage', 'dev-ai-cli-integration', 'dev-refactor-large-files', 'doc-api', 'doc-html-render',
    'doc-module', 'doc-project-status', 'meta-agent-memory', 'meta-ai-token-strategy', 'meta-developer-profile',
    'meta-skill-library', 'stack-flutter'
)

$StateFile = Join-Path $Root 'local\backlog-eval.json'
$Utf8 = New-Object System.Text.UTF8Encoding($false)

# ---- Pembantu -------------------------------------------------------------------------------
function Say([string]$m) { Write-Host $m }
function Head([string]$m) { Write-Host ""; Write-Host "== $m" -ForegroundColor Cyan }

function Confirm-Step([string]$msg) {
    if ($Yes -or $DryRun) { return $true }
    $a = Read-Host "$msg [y/N]"
    return ($a -match '^(y|ya|yes)$')
}

function Invoke-Skill([string[]]$SkillArgs) {
    if ($DryRun) { Say "[dry-run] skill $($SkillArgs -join ' ')"; return 0 }
    & (Join-Path $Root 'skill.ps1') @SkillArgs | Out-Host
    return $LASTEXITCODE
}

function Assert-InRepo([string]$path) {
    $full = [System.IO.Path]::GetFullPath($path)
    if (-not $full.StartsWith($Root, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Menolak menyentuh path di luar repo: $full"
    }
}

function Get-Targets {
    if ($Skills) { return $Skills }
    switch ($Group) {
        'New'     { return $NewSkills }
        'Changed' { return $ChangedSkills }
        'Earlier' { return $EarlierSkills }
        'All'     { return @($NewSkills + $ChangedSkills + $EarlierSkills) }
    }
}

function Read-State {
    if (Test-Path $StateFile) {
        $o = Get-Content $StateFile -Raw | ConvertFrom-Json
        $h = @{}
        foreach ($p in $o.PSObject.Properties) { $h[$p.Name] = [string]$p.Value }
        return $h
    }
    return @{}
}

# ---- Langkah --------------------------------------------------------------------------------
function Step-Eval {
    Head 'Eval + summarize'
    $targets = Get-Targets
    if (-not (Get-Command claude -ErrorAction SilentlyContinue) -and -not $DryRun) {
        throw "Perintah 'claude' (Claude Code) tidak ditemukan. skill eval membutuhkannya."
    }
    if (-not (Get-Command bash -ErrorAction SilentlyContinue)) {
        Write-Warning "bash tidak ada di PATH. Eval dengan place-files.sh butuh Git Bash atau WSL."
    }
    $mode = if ($Full) { 'LENGKAP (3 run + tanpa skill; mahal)' } else { 'cepat (1 run per case)' }
    Say "$($targets.Count) skill, mode $mode. Ini memakai model berbayar."
    if (-not (Confirm-Step "Jalankan eval untuk $($targets.Count) skill?")) { Say 'Dilewati.'; return }

    $state = Read-State
    foreach ($s in $targets) {
        Say ""
        Say "-- $s"
        if (-not (Test-Path "skills\$s")) { $state[$s] = 'TIDAK-ADA'; Say 'skills\' + $s + ' tidak ditemukan.'; continue }
        if (-not (Test-Path "skills\$s\evals")) { $state[$s] = 'TANPA-EVAL'; Say 'Belum punya evals/.'; continue }
        $a = @('eval', $s, '-y')
        if ($Full) { $a += '--full' }
        $rc = Invoke-Skill $a
        if ($rc -eq 0) {
            $rc2 = Invoke-Skill @('summarize', $s, '-y')
            if ($rc2 -eq 0) { $state[$s] = 'LULUS' } else { $state[$s] = 'LULUS-TANPA-RINGKASAN' }
        } else {
            $state[$s] = 'GAGAL'
        }
    }
    if (-not $DryRun) {
        New-Item -ItemType Directory -Force (Split-Path $StateFile) | Out-Null
        [System.IO.File]::WriteAllText($StateFile, ($state | ConvertTo-Json), $Utf8)
    }
    Head 'Ringkasan eval'
    foreach ($s in $targets) {
        $v = if ($state.ContainsKey($s)) { $state[$s] } else { '-' }
        Say ('{0,-28} {1}' -f $s, $v)
    }
    Say ""
    Say "Detail: skills\<nama>\evals\last-run.md. Exit code 0 dari 'skill eval' dianggap lulus;"
    Say "status 'belum lengkap' (ada case tidak teruji) bisa saja ikut terhitung, jadi baca last-run.md sebelum rilis."
}

function Step-Promote {
    Head 'Naikkan draft ke active (hanya skill baru yang lulus eval)'
    $state = Read-State
    $todo = @()
    foreach ($s in $NewSkills) {
        if ($state.ContainsKey($s) -and $state[$s] -like 'LULUS*') { $todo += $s }
    }
    if ($todo.Count -eq 0) { Say 'Tidak ada skill baru berstatus LULUS di local\backlog-eval.json. Jalankan -Step Eval dulu.'; return }
    Say ("Akan dinaikkan: " + ($todo -join ', '))
    if (-not (Confirm-Step 'Ubah status draft menjadi active pada skill di atas?')) { Say 'Dilewati.'; return }
    foreach ($s in $todo) {
        $f = Join-Path $Root "skills\$s\SKILL.md"
        $t = [System.IO.File]::ReadAllText($f)
        $re = New-Object System.Text.RegularExpressions.Regex('(?m)^([ \t]+)status:[ \t]*draft([ \t]*\r?)$')
        if (-not $re.IsMatch($t)) { Say "$s : tidak berstatus draft, dilewati."; continue }
        if ($DryRun) { Say "[dry-run] $s : draft -> active"; continue }
        $n = $re.Replace($t, '${1}status: active${2}', 1)
        [System.IO.File]::WriteAllText($f, $n, $Utf8)
        Say "$s : draft -> active"
    }
}

function Step-Cleanup {
    Head 'Bersihkan berkas usang'
    $items = @(
        'skills\stack-minio',
        'docs\changelog-pending\stack-minio.md',
        'skills\stack-django\evals\docker-compose-deploy\files\env.fixture'
    )
    $found = @()
    foreach ($i in $items) {
        $p = Join-Path $Root $i
        Assert-InRepo $p
        if (Test-Path $p) { $found += $i; Say "ada     : $i" } else { Say "sudah tidak ada: $i" }
    }
    if ($found.Count -eq 0) { Say 'Tidak ada yang perlu dihapus.'; return }
    Say 'Penghapusan permanen (tidak lewat Recycle Bin). Git masih menyimpan versi yang sudah di-commit.'
    if (-not (Confirm-Step 'Hapus berkas di atas?')) { Say 'Dilewati.'; return }
    foreach ($i in $found) {
        $p = Join-Path $Root $i
        if ($DryRun) { Say "[dry-run] hapus $i"; continue }
        Remove-Item -LiteralPath $p -Recurse -Force
        Say "dihapus : $i"
    }
}

function Step-Changelog {
    Head 'Gabungkan changelog pending ke CHANGELOG.md'
    $dir = Join-Path $Root 'docs\changelog-pending'
    $pending = @()
    if (Test-Path $dir) { $pending = @(Get-ChildItem $dir -Filter *.md -File | Sort-Object Name) }
    if ($pending.Count -eq 0) { Say 'Tidak ada berkas pending.'; return }
    Say "$($pending.Count) berkas pending."

    $verFile = Join-Path $Root 'VERSION'
    $cur = ([System.IO.File]::ReadAllText($verFile)).Trim()
    if ($Version) {
        $ver = $Version
    } else {
        $parts = $cur.Split('.')
        if ($parts.Count -ne 3) { throw "VERSION '$cur' bukan MAJOR.MINOR.PATCH. Beri -Version." }
        $ver = '{0}.{1}.0' -f $parts[0], ([int]$parts[1] + 1)
    }
    Say "VERSION sekarang $cur, versi baru $ver (ubah dengan -Version)."
    if (-not (Confirm-Step "Tulis bagian [$ver] di CHANGELOG.md, naikkan VERSION, dan pindahkan berkas pending? Tutup tab editor CHANGELOG.md dulu.")) { Say 'Dilewati.'; return }

    $date = Get-Date -Format 'yyyy-MM-dd'
    $body = "## [$ver] - $date`n`n### Skill`n`n"
    foreach ($f in $pending) {
        $c = [System.IO.File]::ReadAllText($f.FullName).Trim()
        $c = [regex]::Replace($c, '(?m)^(#{2,4}) ', '$1## ')
        $body += $c + "`n`n"
    }
    $cl = Join-Path $Root 'CHANGELOG.md'
    $text = [System.IO.File]::ReadAllText($cl)
    if ($text.Contains("## [$ver]")) { throw "CHANGELOG.md sudah memuat [$ver]. Beri -Version lain." }
    $m = [regex]::Match($text, '(?m)^## \[')
    if (-not $m.Success) { throw 'Tidak menemukan heading versi (## [x.y.z]) di CHANGELOG.md.' }
    $nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
    $insert = $body.Replace("`r`n", "`n").Replace("`n", $nl)
    $new = $text.Substring(0, $m.Index) + $insert + $text.Substring($m.Index)
    if ($DryRun) { Say "[dry-run] sisipkan [$ver] sebelum indeks $($m.Index); VERSION -> $ver; pindahkan $($pending.Count) berkas"; return }

    try {
        [System.IO.File]::WriteAllText($cl, $new, $Utf8)
        [System.IO.File]::WriteAllText($verFile, "$ver`n", $Utf8)
    } catch {
        throw "Gagal menulis (file terkunci editor?): $($_.Exception.Message)"
    }
    $dest = Join-Path $Root "local\changelog-merged\$ver"
    New-Item -ItemType Directory -Force $dest | Out-Null
    foreach ($f in $pending) { Move-Item -LiteralPath $f.FullName -Destination $dest -Force }
    Say "CHANGELOG.md diperbarui ([$ver]), VERSION = $ver."
    Say "Berkas pending dipindah ke local\changelog-merged\$ver\ (bukan dihapus)."
}

function Step-Sync {
    Head 'skill sync (build, cek, preflight, install)'
    if (-not (Confirm-Step 'Jalankan skill sync? Ini memasang skill ke folder AI agent.')) { Say 'Dilewati.'; return }
    $rc = Invoke-Skill @('sync', '-y')
    if ($rc -ne 0) { Write-Warning "skill sync berhenti dengan kode $rc. Baca pesan di atas." }
}

# ---- Jalankan -------------------------------------------------------------------------------
$steps = if ($Step -contains 'All') { @('Eval', 'Promote', 'Cleanup', 'Changelog', 'Sync') } else { $Step }
if ($DryRun) { Say '[dry-run] tidak ada yang dijalankan atau diubah.' }
Say "Repo   : $Root"
Say ("Langkah: " + ($steps -join ' > '))

foreach ($st in $steps) {
    switch ($st) {
        'Eval'      { Step-Eval }
        'Promote'   { Step-Promote }
        'Cleanup'   { Step-Cleanup }
        'Changelog' { Step-Changelog }
        'Sync'      { Step-Sync }
    }
}
Head 'Selesai'
Say 'Berikutnya: git status, tinjau perubahan, lalu commit sendiri.'
