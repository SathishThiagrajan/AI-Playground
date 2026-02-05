from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from typing import Optional

from ..core.config import get_settings
from .schemas import UserInfo

settings = get_settings()

# OAuth2 scheme for bearer tokens
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token", auto_error=False)

JWT_SECRET = settings.secret_key
JWT_ALGORITHM = "HS256"


async def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme)
) -> UserInfo:
    """
    Dependency to get the current authenticated user.
    Extracts and validates the JWT token from the Authorization header.
    """
    if not token:
        # Try to get token from query parameter (useful for testing)
        token = request.query_params.get("token")
    
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id: str = payload.get("sub")
        email: str = payload.get("email")
        name: str = payload.get("name")
        
        if user_id is None or email is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token payload"
            )
        
        return UserInfo(
            id=user_id,
            email=email,
            name=name
        )
    
    except JWTError as e:
        raise HTTPException(
            status_code=401,
            detail=f"Could not validate credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )


async def get_optional_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme)
) -> Optional[UserInfo]:
    """
    Dependency to optionally get the current user.
    Returns None if not authenticated instead of raising an error.
    """
    if not token:
        token = request.query_params.get("token")
    
    if not token:
        return None
    
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return UserInfo(
            id=payload.get("sub"),
            email=payload.get("email"),
            name=payload.get("name")
        )
    except JWTError:
        return None
