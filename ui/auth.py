import os
from fastapi import Header, HTTPException

API_KEY = os.environ.get("AEO_API_KEY", "dev-key")

async def require_api_key(x_api_key: str = Header(default="")):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
