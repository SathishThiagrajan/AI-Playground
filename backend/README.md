# Backend REST API

A Python REST API service built with FastAPI featuring Google OAuth2 authentication.

## Features

- FastAPI framework for high-performance REST API
- Google OAuth2 authentication
- JWT token-based session management
- Protected and public endpoints
- Interactive API documentation (Swagger UI)

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── google_oauth.py  # Google OAuth routes
│   │   ├── dependencies.py  # Auth dependencies
│   │   └── schemas.py       # Pydantic models
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py        # Application settings
│   └── routers/
│       ├── __init__.py
│       └── hello.py         # Hello World endpoint
├── requirements.txt
├── run.py                   # Server entry point
├── .env.example             # Environment template
└── README.md
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create a new project or select existing one
3. Enable the Google+ API
4. Create OAuth 2.0 credentials (Web application)
5. Add authorized redirect URI: `http://localhost:12000/auth/callback`
6. Copy the Client ID and Client Secret

### 3. Set Environment Variables

Copy the example env file and update with your values:

```bash
cp .env.example .env
```

Edit `.env` with your Google OAuth credentials:

```
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
SECRET_KEY=generate-a-secure-random-key
```

### 4. Run the Server

```bash
python run.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 12000 --reload
```

## API Endpoints

### Root
- `GET /` - API health check and info
- `GET /health` - Health check endpoint

### Authentication
- `GET /auth/login` - Get Google OAuth authorization URL
- `GET /auth/login/redirect` - Redirect to Google OAuth login
- `GET /auth/callback` - OAuth callback handler
- `GET /auth/me` - Get current user info (requires auth)
- `POST /auth/logout` - Logout and clear session

### API
- `GET /api/hello` - Hello World (requires authentication)
- `GET /api/hello/public` - Hello World (public, no auth required)

## Usage

### 1. Start Authentication Flow

Get the authorization URL:
```bash
curl http://localhost:12000/auth/login
```

Or navigate directly to:
```
http://localhost:12000/auth/login/redirect
```

### 2. Access Protected Endpoint

After authentication, use the JWT token:
```bash
curl -H "Authorization: Bearer <your-token>" http://localhost:12000/api/hello
```

### 3. Access Public Endpoint

No authentication required:
```bash
curl http://localhost:12000/api/hello/public
```

## API Documentation

Once the server is running, access the interactive documentation:

- Swagger UI: http://localhost:12000/docs
- ReDoc: http://localhost:12000/redoc

## Security Notes

- In production, always use HTTPS
- Change the `SECRET_KEY` to a secure random value
- Configure CORS appropriately for your frontend domain
- Set `https_only=True` for session cookies in production
