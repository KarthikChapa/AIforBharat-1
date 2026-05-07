"""Tender management endpoints (operator-only)."""

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from app.services.auth_service import get_current_user

router = APIRouter()


def _require_operator(authorization: str):
    """Verify the request has a valid operator token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.replace("Bearer ", "")
    user = get_current_user(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if user.role != "operator":
        raise HTTPException(status_code=403, detail="Operator access required")
    return user


class TenderCreate(BaseModel):
    name: str
    department: Optional[str] = None
    estimated_cost: Optional[int] = None


@router.post("/tenders")
async def create_tender(
    tender: TenderCreate,
    authorization: str = Header(default=""),
):
    """Upload/create a new tender (operator only)."""
    _require_operator(authorization)
    return {
        "id": "1",
        "name": tender.name,
        "department": tender.department,
        "estimated_cost": tender.estimated_cost,
        "status": "created",
    }


@router.get("/tenders/{tender_id}")
async def get_tender(tender_id: str, authorization: str = Header(default="")):
    """Get tender details."""
    _require_operator(authorization)
    return {"id": tender_id, "name": "Sample Tender", "status": "active"}


@router.get("/tenders/{tender_id}/criteria")
async def get_criteria(tender_id: str, authorization: str = Header(default="")):
    """Get extracted criteria for a tender."""
    _require_operator(authorization)
    return []


@router.put("/tenders/{tender_id}/criteria")
async def update_criteria(tender_id: str, authorization: str = Header(default="")):
    """Confirm/edit criteria."""
    _require_operator(authorization)
    return {"status": "updated"}


@router.post("/tenders/{tender_id}/bidders")
async def upload_bidder_docs(tender_id: str, authorization: str = Header(default="")):
    """Upload bidder documents."""
    _require_operator(authorization)
    return {"status": "uploaded"}


@router.get("/tenders/{tender_id}/bidders")
async def list_bidders(tender_id: str, authorization: str = Header(default="")):
    """List bidders for a tender."""
    _require_operator(authorization)
    return []
