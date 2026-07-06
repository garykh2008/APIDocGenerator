import json
import os
import tkinter as tk
from tkinter import filedialog
import webview
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional

from backend.parser import parse_prototype, parse_struct, parse_enum, parse_markdown
from backend.exporter import generate_markdown, export_files
from core.config_manager import config_manager

app = FastAPI(title="APIDocGenerator Backend")

# 允許跨域請求 (開發環境 React Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper Functions for native dialogs ---

def select_save_path() -> str:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    path = filedialog.asksaveasfilename(
        title="Export Documentation",
        filetypes=[("HTML Files", "*.html"), ("All Files", "*.*")],
        defaultextension=".html"
    )
    root.destroy()
    return path

def select_open_path() -> str:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    path = filedialog.askopenfilename(
        title="Import Markdown",
        filetypes=[("Markdown Files", "*.md"), ("All Files", "*.*")]
    )
    root.destroy()
    return path

# --- Pydantic Models ---

class PrototypeRequest(BaseModel):
    code: str

class CodeRequest(BaseModel):
    code: str

class ParamItem(BaseModel):
    name: str
    desc: Optional[str] = ""

class MemberItem(BaseModel):
    name: str
    type: Optional[str] = ""
    desc: Optional[str] = ""

class EnumMemberItem(BaseModel):
    name: str
    value: Optional[str] = ""

class StructBlock(BaseModel):
    name: str
    members: List[MemberItem]

class EnumBlock(BaseModel):
    name: str
    members: List[EnumMemberItem]

class ApiItem(BaseModel):
    name: str
    category: Optional[str] = "General"
    prototype: Optional[str] = ""
    description: Optional[str] = ""
    parameters: List[ParamItem] = []
    source: Optional[str] = ""
    structs: List[StructBlock] = []
    enums: List[EnumBlock] = []

class PreviewRequest(BaseModel):
    doc_title: str
    apis: List[ApiItem]

class ExportRequest(BaseModel):
    path: Optional[str] = ""
    doc_title: str
    apis: List[ApiItem]

class ImportRequest(BaseModel):
    content: str

class ImportFileRequest(BaseModel):
    path: Optional[str] = ""

class ThemeRequest(BaseModel):
    theme: str


# --- API Endpoints ---

@app.get("/api/config")
def get_config():
    """取得全域配置與已知類型"""
    theme = config_manager.get_theme()
    
    # 讀取已知型態
    known_types_raw = config_manager.get("Data", "known_types", fallback="[]")
    try:
        known_types = json.loads(known_types_raw)
    except Exception:
        known_types = []
        
    return {
        "theme": theme,
        "known_types": known_types
    }

@app.post("/api/config/theme")
def set_theme(req: ThemeRequest):
    """設定主題"""
    config_manager.set_theme(req.theme)
    return {"status": "success", "theme": req.theme}

@app.get("/api/known_types")
def get_known_types():
    known_types_raw = config_manager.get("Data", "known_types", fallback="[]")
    try:
        return json.loads(known_types_raw)
    except Exception:
        return []

@app.post("/api/known_types")
def save_known_types(types: List[str]):
    config_manager.set("Data", "known_types", json.dumps(types))
    return {"status": "success"}

@app.post("/api/parser/prototype")
def api_parse_prototype(req: PrototypeRequest):
    """解析 C 函式原型，提取參數名稱"""
    try:
        params = parse_prototype(req.code)
        return {"params": params}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/parser/struct")
def api_parse_struct(req: CodeRequest):
    """解析 C Struct 代碼"""
    try:
        data = parse_struct(req.code)
        return data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/parser/enum")
def api_parse_enum(req: CodeRequest):
    """解析 C Enum 代碼"""
    try:
        data = parse_enum(req.code)
        return data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

from backend.exporter import generate_markdown, generate_html, export_files

@app.post("/api/preview")
def api_preview(req: PreviewRequest):
    """即時預覽：生成並回傳 Markdown 與兩種規格的 HTML 網頁內容"""
    apis_dict = [api.model_dump() for api in req.apis]
    md_content = generate_markdown(req.doc_title, apis_dict)
    html_preview = generate_html(req.doc_title, apis_dict, is_preview=True)
    html_full = generate_html(req.doc_title, apis_dict, is_preview=False)
    return {
        "markdown": md_content,
        "html_preview": html_preview,
        "html_full": html_full
    }

preview_window = None

@app.post("/api/preview/detach")
def api_detach_preview():
    """由後端 Python 彈出獨立的原生預覽視窗，解決 Webview2 about:blank 被系統阻擋的問題"""
    global preview_window
    
    if preview_window:
        try:
            preview_window.focus()
            return {"status": "success", "message": "Focused existing window"}
        except Exception:
            preview_window = None
            
    # 決定加載的網址
    static_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
    if os.path.exists(static_path):
        url = "http://127.0.0.1:8000/?mode=preview"
    else:
        url = "http://localhost:5173/?mode=preview"
        
    preview_window = webview.create_window(
        title="API Documentation Preview",
        url=url,
        width=800,
        height=600,
        background_color='#0d1117'
    )
    return {"status": "success", "message": "Created new preview window"}

@app.post("/api/import")
def api_import_markdown(req: ImportRequest):
    """解析傳入的 Markdown 內容，還原為 API JSON 結構"""
    try:
        data = parse_markdown(req.content)
        return data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/import-file")
def api_import_markdown_file(req: Optional[ImportFileRequest] = None):
    """讀取本地 Markdown 檔案並解析 (可選彈出選檔對話框)"""
    try:
        path = req.path if req else None
        if not path:
            path = select_open_path()
            if not path:
                return {"status": "cancelled", "message": "Import cancelled by user"}
        if not os.path.exists(path):
            raise HTTPException(status_code=404, detail=f"File not found: {path}")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        data = parse_markdown(content)
        data["status"] = "success"
        data["path"] = path
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/export")
def api_export(req: ExportRequest):
    """執行匯出，寫入 HTML 與 Markdown 檔案 (可選彈出存檔對話框)"""
    try:
        path = req.path
        if not path:
            path = select_save_path()
            if not path:
                return {"status": "cancelled", "message": "Export cancelled by user"}
        apis_dict = [api.model_dump() for api in req.apis]
        export_files(path, req.doc_title, apis_dict)
        return {"status": "success", "message": f"Successfully exported to {path}", "path": path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 掛載 React 靜態資源 (若 static 目錄存在)
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    @app.get("/")
    def read_root():
        return {"message": "APIDocGenerator backend is running. Static files directory not found. Please build frontend first."}
