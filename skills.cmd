@echo off
REM Pintu masuk CLI skills (cmd.exe). Contoh: skills doctor
where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python "%~dp0scripts\skill_cli.py" %*
) else (
    py -3 "%~dp0scripts\skill_cli.py" %*
)
