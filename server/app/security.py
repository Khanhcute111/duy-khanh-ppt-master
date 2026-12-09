import secrets
from fastapi import Header, HTTPException
from .config import APP_TOKEN

async def require_token(authorization: str = Header(default="")):
    if not APP_TOKEN:
        raise HTTPException(503, "Máy chủ chưa cấu hình APP_TOKEN")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not secrets.compare_digest(token, APP_TOKEN):
        raise HTTPException(401, "Token không hợp lệ")
