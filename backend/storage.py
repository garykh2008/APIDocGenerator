"""
伺服器端專案儲存：使用 SQLite（標準庫）將 API 文件專案持久化。
資料庫檔案位於 DATA_DIR，容器化時掛載該目錄即可保留所有專案。

專案以 name 為唯一鍵：同名再次儲存視為覆寫（upsert）。
"""
import json
import os
import sqlite3
from datetime import datetime, timezone

from core.config_manager import DATA_DIR

DB_PATH = os.path.join(DATA_DIR, "projects.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT UNIQUE NOT NULL,
                doc_title  TEXT NOT NULL DEFAULT '',
                data       TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL DEFAULT ''
            )
            """
        )


_init()


def list_projects() -> list:
    """回傳所有專案的摘要（不含完整 apis 內容）。"""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, name, doc_title, updated_at FROM projects ORDER BY updated_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def get_project(pid: int):
    """取得單一專案的完整內容。"""
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, name, doc_title, data, updated_at FROM projects WHERE id = ?",
            (pid,),
        ).fetchone()
    if not row:
        return None
    result = dict(row)
    try:
        result["apis"] = json.loads(result.pop("data") or "[]")
    except Exception:
        result["apis"] = []
    return result


def save_project(name: str, doc_title: str, apis: list) -> int:
    """依 name upsert 專案，回傳其 id。"""
    name = (name or "Untitled").strip() or "Untitled"
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = json.dumps(apis, ensure_ascii=False)
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO projects (name, doc_title, data, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                doc_title = excluded.doc_title,
                data = excluded.data,
                updated_at = excluded.updated_at
            """,
            (name, doc_title or "", payload, now),
        )
        row = conn.execute("SELECT id FROM projects WHERE name = ?", (name,)).fetchone()
    return row["id"]


def delete_project(pid: int):
    with _connect() as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (pid,))
