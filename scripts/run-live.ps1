param(
    [int]$Port = 5000
)

# 接入真实 MQTT 设备。先在 .env 中填写 MQTT_*，或使用环境变量覆盖。
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "未找到 .venv，请先运行 .\scripts\setup.ps1" -ForegroundColor Red
    exit 1
}

$env:SMARTTEMP_DEMO = "0"
$env:MQTT_ENABLED = "1"
$env:PORT = "$Port"

Write-Host "SmartTemp LIVE → http://127.0.0.1:$Port" -ForegroundColor Cyan
Write-Host "设备主题前缀：$($env:MQTT_TOPIC_PREFIX)" -ForegroundColor DarkGray
& ".\.venv\Scripts\python.exe" app.py
