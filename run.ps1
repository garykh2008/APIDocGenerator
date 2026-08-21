# 本機執行（不使用 Docker）：建置前端後，由 FastAPI 同時提供 API 與網頁。
# 用法： .\run.ps1            啟動於 http://127.0.0.1:8000
#        $env:APIDOC_PASSWORD="secret"; .\run.ps1   啟用密碼保護
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

# 找出可用的 Python 直譯器，並略過 Windows「應用程式執行別名」的商店佔位程式
function Resolve-PythonExe {
    foreach ($name in 'python', 'python3') {
        foreach ($c in @(Get-Command $name -All -ErrorAction SilentlyContinue)) {
            if ($c.Source -and $c.Source -notlike '*\WindowsApps\*') {
                & $c.Source --version *> $null 2>&1
                if ($LASTEXITCODE -eq 0) { return $c.Source }
            }
        }
    }
    foreach ($c in @(Get-Command py -All -ErrorAction SilentlyContinue)) {
        if ($c.Source -and $c.Source -notlike '*\WindowsApps\*') {
            & $c.Source -3 --version *> $null 2>&1
            if ($LASTEXITCODE -eq 0) { return $c.Source }
        }
    }
    return $null
}

$python = Resolve-PythonExe
if (-not $python) {
    Write-Host "ERROR: 找不到可用的 Python 3。" -ForegroundColor Red
    Write-Host "目前 'python' 指令指向 Microsoft Store 的佔位程式。" -ForegroundColor Yellow
    Write-Host "請安裝 Python 3.9+（例如 'scoop install python' 或 python.org）後重試，" -ForegroundColor Yellow
    Write-Host "或到『設定 > 應用程式 > 進階應用程式設定 > 應用程式執行別名』關閉 python.exe 別名。" -ForegroundColor Yellow
    exit 1
}
$pyPre = @()
if ((Split-Path $python -Leaf) -match '^py(\.exe)?$') { $pyPre = @('-3') }
Write-Host "==> Using Python: $python $($pyPre -join ' ')" -ForegroundColor DarkGray

Write-Host "==> Installing Python deps..." -ForegroundColor Cyan
& $python @pyPre -m pip install -r "$root\requirements.txt"

Write-Host "==> Building frontend..." -ForegroundColor Cyan
Push-Location "$root\web"
npm install
npm run build
Pop-Location

Write-Host "==> Starting server on http://127.0.0.1:8000" -ForegroundColor Green
& $python @pyPre -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
