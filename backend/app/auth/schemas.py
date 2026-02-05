from pydantic import BaseModel, EmailStr
from typing import Optional


class UserInfo(BaseModel):
    """User information from Google OAuth."""
    id: str
    email: EmailStr
    name: str
    picture: Optional[str] = None
    given_name: Optional[str] = None
    family_name: Optional[str] = None


class TokenResponse(BaseModel):
    """Token response after successful authentication."""
    access_token: str
    token_type: str = "bearer"
    user: UserInfo


class AuthURL(BaseModel):
    """Google OAuth authorization URL response."""
    authorization_url: str
