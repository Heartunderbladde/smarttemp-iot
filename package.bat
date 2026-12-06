@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\package_release.ps1" %*
if errorlevel 1 pause
