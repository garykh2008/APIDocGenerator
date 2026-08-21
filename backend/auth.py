"""
單一密碼保護：使用環境變數設定共用密碼，登入後發放一組 hmac 簽章的 Bearer token。
全程僅使用 Python 標準庫，不引入額外相依。

環境變數：
  APIDOC_PASSWORD  設定後即啟用密碼保護；未設定則完全開放（適合純內網 / 本機）。
  APIDOC_SECRET    (選填) token 簽章用的密鑰；未設定則由密碼推導。
"""
import hashlib
import hmac
import os

from fastapi import Header, HTTPException

_PASSWORD = os.environ.get("APIDOC_PASSWORD", "")
_SECRET = os.environ.get("APIDOC_SECRET", "") or (_PASSWORD + "::apidoc-static-secret")


def auth_required() -> bool:
    """是否啟用了密碼保護。"""
    return bool(_PASSWORD)


def make_token() -> str:
    """產生（唯一有效的）登入 token。"""
    return hmac.new(_SECRET.encode("utf-8"), b"apidoc-authed", hashlib.sha256).hexdigest()


def check_password(password: str) -> bool:
    """常數時間比對密碼。"""
    if not auth_required():
        return True
    return hmac.compare_digest(password or "", _PASSWORD)


def verify_token(token: str) -> bool:
    """驗證 token 是否合法。未啟用保護時一律通過。"""
    if not auth_required():
        return True
    if not token:
        return False
    return hmac.compare_digest(token, make_token())


def require_auth(authorization: str = Header(default="")):
    """FastAPI 依賴：保護需要授權的端點。"""
    if not auth_required():
        return
    token = authorization.replace("Bearer ", "", 1).strip()
    if not verify_token(token):
        raise HTTPException(status_code=401, detail="Unauthorized")
