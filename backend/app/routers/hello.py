from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ..auth.dependencies import get_current_user, get_optional_user
from ..auth.schemas import UserInfo

router = APIRouter(prefix="/api", tags=["api"])


class HelloResponse(BaseModel):
    """Response model for hello endpoint."""
    message: str
    user: str | None = None


@router.get("/hello", response_model=HelloResponse)
async def hello_world(current_user: UserInfo = Depends(get_current_user)):
    """
    Hello World endpoint.
    Requires authentication - returns a personalized greeting.
    """
    return HelloResponse(
        message="Hello World",
        user=current_user.name
    )


@router.get("/hello/public", response_model=HelloResponse)
async def hello_world_public():
    """
    Public Hello World endpoint.
    Does not require authentication.
    """
    return HelloResponse(message="Hello World")
