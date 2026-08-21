# 部署指南 (Deployment Guide)

APIDocGenerator 是 **FastAPI + React** 的 web app,以 Docker 打包。單一容器同時提供 API 與前端網頁,適合部署在 VPS 或本機。

- 容器內部固定監聽 **8000**。
- 主機埠由環境變數 **`APIDOC_PORT`** 決定(預設 8000),可任意調整以避開衝突。
- `docker-compose.yml` 預設把埠綁在 **`127.0.0.1`**(僅本機),對外一律經反向代理走 HTTPS(見第 7 節)。正式站台網域為 **`docs.garyhsieh-proj.com`**。
- 專案資料(SQLite + 設定)持久化在 **`./data`**(掛載為 volume),更新/重啟不會遺失。

---

## 1. 前置需求

Ubuntu / Debian 系 VPS,安裝 Docker 與 Compose plugin:

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER   # 免 sudo 跑 docker（需重新登入生效）
docker --version && docker compose version
```

---

## 2. 快速部署

```bash
# 1. 取得程式碼
git clone git@github.com:garykh2008/APIDocGenerator.git
cd APIDocGenerator

# 2. 設定環境變數
cp .env.example .env
nano .env            # 至少填 APIDOC_PASSWORD；視需要改 APIDOC_PORT

# 3. 建置並在背景啟動
docker compose up -d --build

# 4. 確認
docker compose ps                 # PORTS 應顯示 0.0.0.0:<PORT>->8000/tcp
docker compose logs -f            # 看到 "Uvicorn running" 即成功（Ctrl+C 離開）
curl -I http://127.0.0.1:8000     # 用你設定的埠自測
```

由於埠綁在 `127.0.0.1`(僅本機),對外存取請透過反向代理:設定好 Caddy(第 7 節)後,瀏覽器開 **`https://docs.garyhsieh-proj.com`**,輸入密碼即可使用。

---

## 3. 環境變數

於 `.env` 設定(docker compose 會自動載入):

| 變數 | 用途 | 預設 |
| :--- | :--- | :--- |
| `APIDOC_PASSWORD` | 存取密碼。**留空 = 完全開放**,僅建議純內網/本機。 | *(空)* |
| `APIDOC_PORT` | 對外的主機埠。 | `8000` |
| `APIDOC_SECRET` | 登入 token 簽章密鑰(選填,留空則由密碼推導)。 | *(空)* |

`.env` 範例:
```ini
APIDOC_PASSWORD=your-strong-password
APIDOC_PORT=8090
# APIDOC_SECRET=
```

> 修改 `.env` 後,執行 `docker compose up -d` 重新套用(會自動重建容器)。

---

## 4. 處理埠衝突

**只有「對外主機埠」會衝突;容器內部的 8000 永遠獨立、不受影響。** 因此換埠只需改 `APIDOC_PORT`,不用動任何程式碼。

### 4.1 先確認是誰佔用
```bash
sudo ss -tulpn | grep :8000
```
- 若使用者是 **`docker-proxy`** → 是某個 Docker 容器在發佈該埠。用以下指令查是哪個容器:
  ```bash
  docker ps --filter "publish=8000" --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
  ```
  若正是 `apidocgenerator`,表示服務其實已在執行,並非衝突。

### 4.2 換一個空閒埠(推薦)
```bash
# 找空閒埠（輸出「可用」者即可）
for p in 8090 9000 9090 8123 8880; do
  ss -tulpn | grep -q ":$p " && echo "$p 已佔用" || echo "$p 可用"
done

# 設定（確保 .env 只有一行 APIDOC_PORT）
grep -q '^APIDOC_PORT=' .env \
  && sed -i 's/^APIDOC_PORT=.*/APIDOC_PORT=8090/' .env \
  || echo 'APIDOC_PORT=8090' >> .env

docker compose up -d
docker compose ps                 # 確認 127.0.0.1:8090->8000/tcp
```
> 因綁在 loopback,換埠**不需**動防火牆;但要同步更新反向代理的目標埠(例如 Caddy 的 `reverse_proxy 127.0.0.1:8090`),否則代理會連不到。

### 4.3 或釋放原本的埠
```bash
docker stop <佔用的容器名>          # 若是其他 Docker 容器
# 或 sudo systemctl stop <服務>    # 若是一般服務
docker compose up -d
```

---

## 5. 防火牆

由於應用埠綁在 `127.0.0.1`(不直接對外),**不需**放行應用埠。對外只需放行反向代理的 HTTP/HTTPS:
```bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```
> 若你選擇不透過代理、直接對外存取(見第 7 節末),才需把 compose 埠改回 `0.0.0.0` 並放行 `APIDOC_PORT`。

---

## 6. 日常維運

```bash
docker compose logs -f                       # 查看日誌
docker compose restart                       # 重啟
docker compose down                          # 停止並移除容器（./data 資料保留）
git pull && docker compose up -d --build     # 更新到最新版本
```

### 備份 / 還原資料
所有專案與設定都在 `./data`:
```bash
tar czf apidoc-data-backup.tar.gz data/      # 備份
tar xzf apidoc-data-backup.tar.gz            # 還原（於專案根目錄）
```

---

## 7. HTTPS / 反向代理

存取密碼以明文傳輸,故對外一律走 HTTPS。`docker-compose.yml` **已預設**把埠綁在 `127.0.0.1`(不直接對外),因此只需設定反向代理即可 —— 無須再改 compose。

> 代理的目標埠須與 `APIDOC_PORT` 一致(預設 8000);若改過埠,請同步更新下方的 `127.0.0.1:<PORT>`。

### 選項 A：Caddy(自動申請/續期 TLS 憑證,最省事)
`/etc/caddy/Caddyfile`:
```
docs.garyhsieh-proj.com {
    reverse_proxy 127.0.0.1:8000
}
```
```bash
sudo systemctl reload caddy
```

### 選項 B：Nginx
```nginx
server {
    listen 80;
    server_name docs.garyhsieh-proj.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
再用 `certbot --nginx -d docs.garyhsieh-proj.com` 申請憑證。

設定完成後,從 `https://docs.garyhsieh-proj.com` 存取。

### 不透過代理、直接對外(不建議用於正式站)
把 compose 的埠改回對外綁定並放行防火牆:
```yaml
    ports:
      - "${APIDOC_PORT:-8000}:8000"
```
```bash
docker compose up -d
sudo ufw allow ${APIDOC_PORT}/tcp
```
存取為 `http://<VPS_IP>:<PORT>`(明文,僅建議內網/測試)。

---

## 8. 本機執行(不使用 Docker)

需 Python 3.9+ 與 Node 18+(Windows PowerShell):
```powershell
./run.ps1     # 建置前端並在 :8000 提供服務
./dev.ps1     # 開發模式：後端 :8000 + Vite 熱重載 :5173
```
啟用密碼:`$env:APIDOC_PASSWORD = "your-secret"; ./run.ps1`

---

## 9. 疑難排解

| 症狀 | 檢查 |
| :--- | :--- |
| 開網頁一直轉圈/連不上 | `docker compose ps` 是否 running;`docker compose logs` 有無錯誤;防火牆是否放行該埠 |
| 網頁開得了但操作皆失敗 | 後端未起或埠對映錯誤;`curl -I http://127.0.0.1:<PORT>` 應回 200 |
| 一直要求輸入密碼/密碼無效 | `.env` 的 `APIDOC_PASSWORD` 是否正確;改後有無 `docker compose up -d` 重新套用 |
| 資料不見了 | 確認 `./data` 目錄存在且為 volume 掛載;不要 `docker compose down -v`(會刪 volume) |
| 改了 `APIDOC_PORT` 沒生效 | `.env` 是否有重複的 `APIDOC_PORT` 行(`grep APIDOC_PORT .env`);需 `docker compose up -d` 而非只 restart |
