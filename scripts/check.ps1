# 提交前自检：语法编译 + 单元测试 + Git 空白字符检查
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "未找到 .venv，请先运行 .\scripts\setup.ps1" -ForegroundColor Red
    exit 1
}

Write-Host "[1/3] Python 语法编译" -ForegroundColor Cyan
& $python -m compileall -q app.py wsgi.py smarttemp tests tools

Write-Host "[2/3] 单元测试" -ForegroundColor Cyan
& $python -m pytest -q

if (Get-Command git -ErrorAction SilentlyContinue) {
    Write-Host "[3/3] Git 空白字符检查" -ForegroundColor Cyan
    git diff --check
    git diff --cached --check
} else {
    Write-Host "[3/3] 未安装 Git，跳过" -ForegroundColor DarkGray
}

Write-Host "自检通过。" -ForegroundColor Green
