"""Review queue endpoints (operator-only)."""

from fastapi import APIRouter, Header, HTTPException
from app.services.auth_service import get_current_user

router = APIRouter()


def _require_operator(authorization: str):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.replace("Bearer ", "")
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if user.role != "operator":
        raise HTTPException(status_code=403, detail="Operator access required")
    return user


@router.get("/reviews")
async def get_review_queue(authorization: str = Header(default="")):
    """Get items in the review queue."""
    _require_operator(authorization)
    return []


@router.put("/reviews/{review_id}")
async def submit_review(review_id: str, authorization: str = Header(default="")):
    """Submit a human review decision."""
    _require_operator(authorization)
    return {"id": review_id, "status": "reviewed"}
