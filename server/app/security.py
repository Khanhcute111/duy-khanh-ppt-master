import secrets
from fastapi import Header, HTTPException
from . import config

async def require_token(authorization: str = Header(default="", alias="Authorization")):
    expected = (config.APP_TOKEN or "").strip()
    supplied = (authorization or "").strip()
    if not expected:
        raise HTTPException(503, "Máy chủ chưa cấu hình APP_TOKEN trong Environment")
    parts = supplied.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(401, "Thiếu Authorization Bearer token")
    token = parts[1].strip()
    if not secrets.compare_digest(token, expected):
        raise HTTPException(401, "Token không khớp APP_TOKEN trên Render. Hãy kiểm tra đúng dịch vụ và Save Changes.")
