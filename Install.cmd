@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0manage-cursors.ps1" -Action Install
if errorlevel 1 (
    echo.
    pause
    exit /b 1
)
exit /b 0
