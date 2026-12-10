import secrets
from fastapi import Header, HTTPException

# Public demo token requested by the owner. This bypasses Render Environment mismatch.
APP_TOKEN = "DKZ"

async def require_token(authorization: str = Header(default="", alias="Authorization")):
    supplied = (authorization or "").strip()
    parts = supplied.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(401, "Hãy nhập App Token: DKZ")
    if not secrets.compare_digest(parts[1].strip(), APP_TOKEN):
        raise HTTPException(401, "App Token chưa đúng. Token hiện tại là DKZ")
