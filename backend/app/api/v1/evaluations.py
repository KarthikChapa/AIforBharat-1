"""Evaluation endpoints (operator-only)."""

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


@router.get("/evaluations")
async def list_evaluations(authorization: str = Header(default="")):
    """List all evaluations."""
    _require_operator(authorization)
    return []


@router.get("/evaluations/{eval_id}")
async def get_evaluation(eval_id: str, authorization: str = Header(default="")):
    """Get evaluation results."""
    _require_operator(authorization)
    return {"id": eval_id, "status": "completed"}


@router.post("/evaluations")
async def trigger_evaluation(authorization: str = Header(default="")):
    """Trigger a new evaluation."""
    _require_operator(authorization)
    return {"id": "eval_1", "status": "started"}


@router.get("/evaluations/{eval_id}/verdicts")
async def get_verdicts(eval_id: str, authorization: str = Header(default="")):
    """Get all verdicts for an evaluation."""
    _require_operator(authorization)
    return []
