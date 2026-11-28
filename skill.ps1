# Pintu masuk CLI skill (Windows PowerShell 5.1+ / PowerShell 7). Contoh: .\skill.ps1 doctor
# Jika diblokir execution policy:  powershell -ExecutionPolicy Bypass -File .\skill.ps1 doctor
$extra = @()
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    $py = Get-Command py -ErrorAction SilentlyContinue
    $extra = @("-3")
}
if (-not $py) { Write-Error "Python 3 tidak ditemukan. Pasang dari python.org lalu buka ulang terminal."; exit 1 }
& $py.Source @extra "$PSScriptRoot\scripts\skill_cli.py" @args
exit $LASTEXITCODE
