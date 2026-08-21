# 開發模式：後端 (uvicorn --reload) + 前端 (vite dev) 兩個視窗。
# 前端 http://localhost:5173 會透過 vite proxy 將 /api 轉到後端 :8000。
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
    Write-Host "ERROR: 找不到可用的 Python 3（'python' 指向 Microsoft Store 佔位程式）。" -ForegroundColor Red
    Write-Host "請安裝 Python 3.9+ 後重試。" -ForegroundColor Yellow
    exit 1
}
$pyArg = ""
if ((Split-Path $python -Leaf) -match '^py(\.exe)?$') { $pyArg = "-3 " }

$backendCmd = "cd '$root'; & '$python' $pyArg-m uvicorn backend.main:app --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\web'; npm install; npm run dev"

Write-Host "Backend  : http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Frontend : http://localhost:5173 (open this)" -ForegroundColor Green
