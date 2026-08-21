# --- Stage 1: 建置 React 前端 ---
FROM node:20-alpine AS frontend
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
# vite 設定 outDir 為 ../static，因此產物落在 /static
RUN npm run build

# --- Stage 2: Python 執行環境 ---
FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 後端與核心邏輯
COPY backend/ ./backend/
COPY core/ ./core/

# 前端建置產物
COPY --from=frontend /static ./static

# 資料目錄（掛載 volume 以持久化）
ENV APIDOC_DATA_DIR=/data
VOLUME ["/data"]

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
