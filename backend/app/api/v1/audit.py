"""Audit trail endpoints (operator-only)."""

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


@router.get("/audit")
async def get_audit_trail(authorization: str = Header(default="")):
    """Query audit trail (paginated)."""
    _require_operator(authorization)
    return []


@router.get("/audit/{entity_type}/{entity_id}")
async def get_entity_audit(
    entity_type: str, entity_id: str, authorization: str = Header(default="")
):
    """Get audit trail for a specific entity."""
    _require_operator(authorization)
    return []
