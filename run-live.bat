@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run-live.ps1" %*
if errorlevel 1 pause
