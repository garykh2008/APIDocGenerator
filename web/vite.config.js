import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    tailwindcss()
  ],
  build: {
    // 直接輸出到專案根目錄的 static/，供 FastAPI 掛載提供
    outDir: '../static',
    emptyOutDir: true,
  },
  server: {
    // 開發時將 API 請求代理到 FastAPI 後端，讓前端可用同源相對路徑呼叫
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
