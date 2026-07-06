import sys
import threading
import uvicorn
import webview
import os

from backend.main import app

def start_fastapi():
    # 啟動 FastAPI 服務，將 log_level 設為 warning 避免干擾主視窗
    # 在打包後的單一執行檔中，必須直接傳入 app 實例而不能用字串導入，以防止 importlib 載入失敗
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

if __name__ == "__main__":
    # 1. 在背景執行緒啟動 FastAPI 後端
    t = threading.Thread(target=start_fastapi, daemon=True)
    t.start()

    # 2. 決定前端加載網址
    static_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    
    # 若存在 static 目錄則載入生產環境 API 連接，否則連接 Vite 開發伺服器 (http://localhost:5173)
    if os.path.exists(static_path):
        url = "http://127.0.0.1:8000"
    else:
        url = "http://localhost:5173"

    # 3. 建立並啟動 pywebview 桌面外殼視窗
    webview.create_window(
        title="APIDocGenerator v2.0",
        url=url,
        width=1280,
        height=800,
        min_size=(1024, 700),
        background_color='#1e222b'
    )
    
    # 啟動視窗事件循環
    webview.start()
