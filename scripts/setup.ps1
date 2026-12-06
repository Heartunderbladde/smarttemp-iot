# 一键准备开发环境（Windows PowerShell）
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv")) {
    Write-Host "[1/3] 创建虚拟环境 .venv ..." -ForegroundColor Cyan
    python -m venv .venv
} else {
    Write-Host "[1/3] 已存在 .venv，跳过创建" -ForegroundColor DarkGray
}

Write-Host "[2/3] 安装依赖 ..." -ForegroundColor Cyan
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[3/3] 已从 .env.example 生成 .env（默认演示模式）" -ForegroundColor Green
} else {
    Write-Host "[3/3] 已存在 .env，未覆盖" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "环境就绪。运行演示：" -ForegroundColor Green
Write-Host "  .\scripts\run-demo.ps1" -ForegroundColor Yellow
Write-Host "运行测试：" -ForegroundColor Green
Write-Host "  .\scripts\test.ps1" -ForegroundColor Yellow
