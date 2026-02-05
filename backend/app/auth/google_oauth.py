from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth
from jose import jwt
from datetime import datetime, timedelta
import httpx

from ..core.config import get_settings
from .schemas import TokenResponse, UserInfo, AuthURL

router = APIRouter(prefix="/auth", tags=["authentication"])

settings = get_settings()

# Initialize OAuth client
oauth = OAuth()

# Register Google OAuth provider
oauth.register(
    name="google",
    client_id=settings.google_client_id,
    client_secret=settings.google_client_secret,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile"
    }
)

JWT_SECRET = settings.secret_key
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24


def create_access_token(user_info: dict) -> str:
    """Create a JWT access token for the authenticated user."""
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode = {
        "sub": user_info["id"],
        "email": user_info["email"],
        "name": user_info["name"],
        "exp": expire
    }
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode and verify a JWT access token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/login", response_model=AuthURL)
async def login(request: Request):
    """
    Get the Google OAuth authorization URL.
    Redirect users to this URL to initiate the OAuth flow.
    """
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET."
        )
    
    redirect_uri = settings.google_redirect_uri
    authorization_url = await oauth.google.create_authorization_url(redirect_uri)
    
    # Store state in session for CSRF protection
    request.session["oauth_state"] = authorization_url.get("state")
    
    return AuthURL(authorization_url=authorization_url["url"])


@router.get("/login/redirect")
async def login_redirect(request: Request):
    """
    Redirect to Google OAuth login page directly.
    Alternative to getting the URL via /auth/login endpoint.
    """
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET."
        )
    
    redirect_uri = settings.google_redirect_uri
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/callback")
async def auth_callback(request: Request):
    """
    Handle the OAuth callback from Google.
    Exchange the authorization code for tokens and return user info.
    """
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth callback failed: {str(e)}")
    
    # Get user info from the ID token
    user_data = token.get("userinfo")
    if not user_data:
        raise HTTPException(status_code=400, detail="Failed to get user info")
    
    user_info = UserInfo(
        id=user_data["sub"],
        email=user_data["email"],
        name=user_data.get("name", user_data["email"]),
        picture=user_data.get("picture"),
        given_name=user_data.get("given_name"),
        family_name=user_data.get("family_name")
    )
    
    # Create JWT token for the user
    access_token = create_access_token(user_info.model_dump())
    
    # Redirect to frontend with token (in production, use secure cookie or other method)
    frontend_redirect = f"{settings.frontend_url}?token={access_token}"
    return RedirectResponse(url=frontend_redirect)


@router.get("/callback/json", response_model=TokenResponse)
async def auth_callback_json(request: Request):
    """
    Handle the OAuth callback and return JSON response.
    Useful for SPA applications that handle the redirect themselves.
    """
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth callback failed: {str(e)}")
    
    user_data = token.get("userinfo")
    if not user_data:
        raise HTTPException(status_code=400, detail="Failed to get user info")
    
    user_info = UserInfo(
        id=user_data["sub"],
        email=user_data["email"],
        name=user_data.get("name", user_data["email"]),
        picture=user_data.get("picture"),
        given_name=user_data.get("given_name"),
        family_name=user_data.get("family_name")
    )
    
    access_token = create_access_token(user_info.model_dump())
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=user_info
    )


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(request: Request):
    """
    Get the current authenticated user's information.
    Requires a valid JWT token in the Authorization header.
    """
    from .dependencies import get_current_user
    user = await get_current_user(request)
    return user


@router.post("/logout")
async def logout(request: Request):
    """
    Logout the current user.
    Clears the session on the server side.
    """
    request.session.clear()
    return {"message": "Successfully logged out"}
