# 本機執行（不使用 Docker）：建置前端後，由 FastAPI 同時提供 API 與網頁。
# 用法： .\run.ps1            啟動於 http://127.0.0.1:8000
#        $env:APIDOC_PASSWORD="secret"; .\run.ps1   啟用密碼保護
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "==> Installing Python deps..." -ForegroundColor Cyan
python -m pip install -r "$root\requirements.txt"

Write-Host "==> Building frontend..." -ForegroundColor Cyan
Push-Location "$root\web"
npm install
npm run build
Pop-Location

Write-Host "==> Starting server on http://127.0.0.1:8000" -ForegroundColor Green
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
