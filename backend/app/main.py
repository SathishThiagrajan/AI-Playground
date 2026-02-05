from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .core.config import get_settings
from .auth import google_auth_router
from .routers import hello_router

settings = get_settings()

# Get paths
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent  # /workspace/project
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="Backend REST API with Google OAuth2 authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add session middleware (required for OAuth state management)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="session",
    max_age=3600,  # 1 hour
    same_site="lax",
    https_only=False  # Set to True in production with HTTPS
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (CSS, JS)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

# Include routers
app.include_router(google_auth_router)
app.include_router(hello_router)


@app.get("/", response_class=HTMLResponse, tags=["root"])
async def root(request: Request):
    """Serve the main application page."""
    html_file = FRONTEND_DIR / "index.html"
    return HTMLResponse(content=html_file.read_text(), status_code=200)


@app.get("/api", tags=["root"])
async def api_info():
    """API info endpoint."""
    return {
        "message": "Backend REST API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
