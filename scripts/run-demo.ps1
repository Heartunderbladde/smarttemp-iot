param(
    [int]$Port = 5000
)

# 无硬件演示：模拟器持续生成数据，适合开发、截图和课堂答辩。
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "未找到 .venv，请先运行 .\scripts\setup.ps1" -ForegroundColor Red
    exit 1
}

$env:SMARTTEMP_DEMO = "1"
$env:START_BACKGROUND = "1"
$env:PORT = "$Port"

Write-Host "SmartTemp DEMO → http://127.0.0.1:$Port" -ForegroundColor Cyan
Write-Host "按 Ctrl+C 停止；数据会写入 data/smarttemp.db" -ForegroundColor DarkGray
& ".\.venv\Scripts\python.exe" app.py
