"""TenderIQ Backend - FastAPI Application Entry Point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import auth, public, tenders, evaluations, reviews, audit, contractor

app = FastAPI(
    title="TenderIQ API",
    description="AI-Based Tender Evaluation and Eligibility Analysis Platform",
    version="0.1.0",
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Route Registration ──────────────────────────────────────────────────────

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(public.router, prefix="/api/v1/public", tags=["Public"])
app.include_router(tenders.router, prefix="/api/v1", tags=["Tenders"])
app.include_router(evaluations.router, prefix="/api/v1", tags=["Evaluations"])
app.include_router(reviews.router, prefix="/api/v1", tags=["Reviews"])
app.include_router(audit.router, prefix="/api/v1", tags=["Audit"])
app.include_router(contractor.router, prefix="/api/v1/contractor", tags=["Contractor"])


# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "tenderiq-backend", "version": "0.1.0"}


@app.get("/api/v1/metrics")
async def metrics():
    """System metrics endpoint."""
    return {
        "total_tenders": 1,
        "total_evaluations": 3,
        "models_status": "healthy",
        "pipeline_status": "active",
    }
