"""
後端邏輯測試（不需啟動伺服器、不需額外套件，標準庫即可）。

執行：
    python test_backend.py           # 直接執行，自我驗證
    pytest test_backend.py           # 或用 pytest

測試設定為使用暫存資料目錄，不會汙染實際的 ./data。
"""
import os
import tempfile

# 讓 config_manager / storage 寫入暫存目錄，必須在匯入 backend 之前設定
os.environ["APIDOC_DATA_DIR"] = tempfile.mkdtemp(prefix="apidoc_test_")

from backend.parser import parse_prototype, parse_struct, parse_enum, parse_markdown
from backend.exporter import generate_markdown, generate_html
from backend import auth, storage


SAMPLE_API = {
    "name": "init_device",
    "category": "System",
    "prototype": "int init_device(int port, char *name);",
    "description": "Initialize the device; returns status code",
    "parameters": [
        {"name": "port", "desc": "port number"},
        {"name": "name", "desc": "device name"},
    ],
    "source": "core/driver/device.c",
    "structs": [
        {"name": "struct Config", "members": [
            {"name": "id", "type": "uint32_t", "desc": "identifier"},
            {"name": "flags", "type": "int", "desc": "option flags"},
        ]},
    ],
    "enums": [
        {"name": "enum State", "members": [
            {"name": "IDLE", "value": "0"},
            {"name": "RUNNING", "value": ""},
        ]},
    ],
}


def test_parse_prototype():
    params = parse_prototype("int add(int a, char *b);")
    names = [p["name"] for p in params]
    assert names == ["a", "b"], names


def test_parse_prototype_void():
    assert parse_prototype("void reset(void);") == []


def test_parse_struct():
    data = parse_struct("struct Config {\n  uint32_t id;\n  int flags;\n};")
    assert "Config" in data["name"]
    member_names = [m["name"] for m in data["members"]]
    assert "id" in member_names and "flags" in member_names, member_names


def test_parse_enum():
    data = parse_enum("enum State {\n  IDLE = 0,\n  RUNNING,\n};")
    names = [m["name"] for m in data["members"]]
    assert "IDLE" in names and "RUNNING" in names, names


def test_generate_markdown():
    md = generate_markdown("My Doc", [SAMPLE_API])
    assert "# My Doc" in md
    assert "init_device" in md
    assert "`port`" in md
    assert "```c" in md  # prototype code fence


def test_generate_html():
    html = generate_html("My Doc", [SAMPLE_API])
    assert "<title>My Doc</title>" in html
    assert "init_device" in html
    assert "data-category='System'" in html  # sidebar filter attribute


def test_markdown_roundtrip():
    """匯出 Markdown 後再匯入，核心欄位應保留。"""
    md = generate_markdown("Round Trip", [SAMPLE_API])
    parsed = parse_markdown(md)
    assert parsed["doc_title"] == "Round Trip"
    assert len(parsed["apis"]) == 1
    api = parsed["apis"][0]
    assert api["name"] == "init_device"
    assert api["category"] == "System"
    param_names = [p["name"] for p in api["parameters"]]
    assert param_names == ["port", "name"], param_names


def test_auth_token(monkeypatch=None):
    """驗證 token 的產生與檢核（透過改寫模組層級密碼）。"""
    # 未設密碼 → 完全開放
    auth._PASSWORD = ""
    assert auth.auth_required() is False
    assert auth.verify_token("") is True

    # 設密碼 → 需正確 token
    auth._PASSWORD = "secret"
    auth._SECRET = "secret::apidoc-static-secret"
    assert auth.auth_required() is True
    assert auth.check_password("secret") is True
    assert auth.check_password("wrong") is False
    good = auth.make_token()
    assert auth.verify_token(good) is True
    assert auth.verify_token("garbage") is False
    assert auth.verify_token("") is False
    # 還原
    auth._PASSWORD = ""


def test_storage_crud():
    pid = storage.save_project("TestProject", "My Doc", [SAMPLE_API])
    assert isinstance(pid, int)

    listed = storage.list_projects()
    assert any(p["id"] == pid for p in listed)

    full = storage.get_project(pid)
    assert full["name"] == "TestProject"
    assert len(full["apis"]) == 1
    assert full["apis"][0]["name"] == "init_device"

    # 同名再存 = upsert（不新增列）
    pid2 = storage.save_project("TestProject", "Changed Title", [])
    assert pid2 == pid
    assert storage.get_project(pid)["doc_title"] == "Changed Title"

    storage.delete_project(pid)
    assert storage.get_project(pid) is None


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except Exception as e:
            failed += 1
            print(f"FAIL  {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    raise SystemExit(1 if failed else 0)
