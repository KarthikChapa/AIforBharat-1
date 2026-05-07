"""Public endpoints - no authentication required."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/tenders")
async def get_public_tenders():
    """Get list of published tenders (public summary view)."""
    return [
        {
            "id": "1",
            "title": "Construction of Multi-Storey Residential Quarters for CRPF",
            "department": "CRPF",
            "estimated_cost": 185000000,
            "submission_deadline": "2025-04-15",
            "status": "under_evaluation",
        }
    ]


@router.get("/tenders/{tender_id}")
async def get_public_tender_detail(tender_id: str):
    """Get tender public details."""
    return {
        "id": tender_id,
        "title": "Construction of Multi-Storey Residential Quarters for CRPF",
        "department": "CRPF",
        "estimated_cost": 185000000,
        "scope": "Construction of 3 blocks of G+4 residential quarters (96 units)",
        "submission_deadline": "2025-04-15",
        "status": "under_evaluation",
    }


@router.get("/awards")
async def get_public_awards():
    """Get published contract awards."""
    return [
        {
            "tender_id": "1",
            "tender_title": "Construction of Multi-Storey Residential Quarters",
            "awarded_to": "Rajendra Construction Pvt. Ltd.",
            "contract_value": 178500000,
            "award_date": "2025-05-01",
        }
    ]


@router.get("/stats")
async def get_public_stats():
    """Get aggregate public KPIs."""
    return {
        "total_tenders": 12,
        "total_bidders_evaluated": 47,
        "avg_processing_time_hours": 2.5,
        "digital_adoption_rate": 0.85,
        "avg_bids_per_tender": 3.9,
    }
