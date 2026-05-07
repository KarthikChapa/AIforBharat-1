"""Contractor-specific endpoints."""

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.auth_service import get_current_user

router = APIRouter()


def _require_contractor(authorization: str):
    """Verify the request has a valid contractor token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.replace("Bearer ", "")
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if user.role != "contractor":
        raise HTTPException(status_code=403, detail="Contractor access required")
    return user


class SubmissionCreate(BaseModel):
    tender_id: str
    documents: list = []


@router.get("/tenders")
async def get_available_tenders(authorization: str = Header(default="")):
    """Get tenders available for bidding."""
    _require_contractor(authorization)
    return [
        {
            "id": "1",
            "title": "Construction of Multi-Storey Residential Quarters",
            "department": "CRPF",
            "deadline": "2025-04-15",
            "status": "open",
        }
    ]


@router.post("/submissions")
async def submit_bid(
    submission: SubmissionCreate,
    authorization: str = Header(default=""),
):
    """Submit a bid for a tender."""
    _require_contractor(authorization)
    return {
        "id": "sub_1",
        "tender_id": submission.tender_id,
        "status": "submitted",
        "submitted_at": "2025-04-10T10:30:00",
    }


@router.get("/submissions")
async def get_own_submissions(authorization: str = Header(default="")):
    """Get contractor's own submissions."""
    _require_contractor(authorization)
    return []


@router.get("/submissions/{submission_id}")
async def get_submission_detail(submission_id: str, authorization: str = Header(default="")):
    """Get submission detail with status."""
    _require_contractor(authorization)
    return {"id": submission_id, "status": "under_evaluation"}


@router.get("/performance")
async def get_performance(authorization: str = Header(default="")):
    """Get contractor's performance score."""
    _require_contractor(authorization)
    return {
        "overall_score": 82,
        "dimensions": {
            "timeliness": 85,
            "quality": 90,
            "compliance": 78,
            "cost_management": 80,
            "communication": 75,
        },
        "trend": "improving",
    }


@router.get("/notifications")
async def get_notifications(authorization: str = Header(default="")):
    """Get contractor's notifications."""
    _require_contractor(authorization)
    return []
