param(
    [string]$Version = "v1.0.0",
    [switch]$SkipTests
)

# 生成课程提交包：git archive zip + 完整历史 bundle + SHA256。
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$git = (Get-Command git -ErrorAction SilentlyContinue).Source
if (-not $git -and (Test-Path "C:\Program Files\Git\cmd\git.exe")) {
    $git = "C:\Program Files\Git\cmd\git.exe"
}
if (-not $git) {
    Write-Host "未找到 Git，请先安装 Git 或把 Git 加入 PATH。" -ForegroundColor Red
    exit 1
}

$dirty = & $git status --porcelain
if ($dirty) {
    Write-Host "工作区有未提交改动，请先提交或 stash：" -ForegroundColor Red
    $dirty
    exit 1
}

$forbidden = & $git ls-files | Select-String -Pattern '(^|/)\.env$|^firmware/config\.py$|.*\.db$|.*\.log$'
if ($forbidden) {
    Write-Host "发现不应提交的敏感/数据文件：" -ForegroundColor Red
    $forbidden
    exit 1
}

if (-not $SkipTests) {
    if (-not (Test-Path ".venv\Scripts\python.exe")) {
        Write-Host "未找到 .venv，请先运行 .\scripts\setup.ps1" -ForegroundColor Red
        exit 1
    }
    Write-Host "运行测试..." -ForegroundColor Cyan
    & ".\.venv\Scripts\python.exe" -m pytest -q
}

$sha = (& $git rev-parse --short HEAD).Trim()
$date = Get-Date -Format "yyyyMMdd-HHmm"
$name = "SmartTemp_${Version}_${date}_${sha}"
$dist = Join-Path $root "dist"
New-Item -ItemType Directory -Force -Path $dist | Out-Null

$zip = Join-Path $dist "$name.zip"
$bundle = Join-Path $dist "$name.bundle"
$manifest = Join-Path $dist "MANIFEST.txt"

Write-Host "生成源码包 $zip ..." -ForegroundColor Cyan
& $git archive --format=zip --output="$zip" HEAD

Write-Host "生成 Git 历史包 $bundle ..." -ForegroundColor Cyan
& $git bundle create "$bundle" --all

$lines = @(
    "SmartTemp release",
    "Version: $Version",
    "Commit: $sha",
    "Built: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss K')",
    "Files: $(& $git ls-files | Measure-Object | Select-Object -ExpandProperty Count)",
    "Note: zip contains tracked files only; bundle contains full history."
)
$lines | Set-Content -Path $manifest -Encoding UTF8

$hashLines = Get-ChildItem $dist -File | Where-Object { $_.Name -ne "SHA256SUMS.txt" } | ForEach-Object {
    $hash = (Get-FileHash -Algorithm SHA256 $_.FullName).Hash.ToLower()
    "$hash  $($_.Name)"
}
$hashLines | Set-Content -Path (Join-Path $dist "SHA256SUMS.txt") -Encoding ASCII

Write-Host ""
Write-Host "打包完成：" -ForegroundColor Green
Get-ChildItem $dist | Select-Object Name, @{Name = "MB"; Expression = { [math]::Round($_.Length / 1MB, 2) } } | Format-Table -AutoSize
Write-Host "请解压 zip 到干净目录，按 README 再跑一次。" -ForegroundColor Yellow
