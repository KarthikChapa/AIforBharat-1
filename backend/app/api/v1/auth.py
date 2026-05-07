"""Authentication endpoints (dummy for prototype)."""

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from app.services.auth_service import authenticate, get_current_user, logout

router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str
    role: str  # "operator" or "contractor"


class LoginResponse(BaseModel):
    is_authenticated: bool
    role: str
    token: str
    user: dict


class UserResponse(BaseModel):
    name: str
    email: str
    role: str
    department: Optional[str] = None
    company: Optional[str] = None


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login endpoint - accepts any credentials (prototype)."""
    if request.role not in ("operator", "contractor"):
        raise HTTPException(status_code=422, detail="Role must be 'operator' or 'contractor'")

    result = authenticate(
        email=request.email,
        password=request.password,
        role=request.role,
    )

    return LoginResponse(
        is_authenticated=result.is_authenticated,
        role=result.role,
        token=result.token,
        user={
            "name": result.user.name,
            "email": result.user.email,
            "role": result.user.role,
            "department": result.user.department,
            "company": result.user.company,
        },
    )


@router.get("/me", response_model=UserResponse)
async def get_me(authorization: Optional[str] = Header(default=None)):
    """Get current user info from token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    token = authorization.replace("Bearer ", "") if authorization else ""
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return UserResponse(
        name=user.name,
        email=user.email,
        role=user.role,
        department=user.department,
        company=user.company,
    )


@router.post("/logout")
async def logout_endpoint(authorization: str = ""):
    """Logout - invalidate token."""
    token = authorization.replace("Bearer ", "") if authorization else ""
    logout(token)
    return {"status": "logged_out"}
