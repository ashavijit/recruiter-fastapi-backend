from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.utils import get_current_user_email

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials
    return get_current_user_email(token)


async def get_current_user_websocket(token: str) -> str:
    return get_current_user_email(token) 