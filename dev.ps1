# 開發模式：後端 (uvicorn --reload) + 前端 (vite dev) 兩個視窗。
# 前端 http://localhost:5173 會透過 vite proxy 將 /api 轉到後端 :8000。
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; python -m uvicorn backend.main:app --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\web'; npm install; npm run dev"

Write-Host "Backend  : http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Frontend : http://localhost:5173 (open this)" -ForegroundColor Green
