"""Integration tests for API endpoints.

Tests the FastAPI endpoints for all three portals:
- Public endpoints (no auth)
- Operator endpoints (requires operator role)
- Contractor endpoints (requires contractor role)
"""

import pytest


class TestPublicEndpoints:
    """Test public API endpoints (no authentication required)."""

    def test_get_public_tenders(self, client):
        """GET /api/v1/public/tenders should return published tenders."""
        response = client.get("/api/v1/public/tenders")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_public_tender_detail(self, client):
        """GET /api/v1/public/tenders/{id} should return tender public info."""
        response = client.get("/api/v1/public/tenders/1")
        assert response.status_code in (200, 404)  # 404 if no data yet

    def test_get_public_awards(self, client):
        """GET /api/v1/public/awards should return published awards."""
        response = client.get("/api/v1/public/awards")
        assert response.status_code == 200

    def test_get_public_stats(self, client):
        """GET /api/v1/public/stats should return aggregate KPIs."""
        response = client.get("/api/v1/public/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_tenders" in data
        assert "total_bidders_evaluated" in data

    def test_health_check(self, client):
        """GET /api/v1/health should return healthy status."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAuthEndpoints:
    """Test authentication endpoints."""

    def test_login_operator(self, client):
        """POST /api/v1/auth/login with operator role should succeed."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "officer@crpf.gov.in",
                "password": "demo1234",
                "role": "operator",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "operator"
        assert "token" in data

    def test_login_contractor(self, client):
        """POST /api/v1/auth/login with contractor role should succeed."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "rajendra@constructions.co.in",
                "password": "demo1234",
                "role": "contractor",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "contractor"
        assert "token" in data

    def test_login_invalid_role(self, client):
        """POST /api/v1/auth/login with invalid role should fail."""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "test@test.com",
                "password": "test",
                "role": "superadmin",
            },
        )
        assert response.status_code == 422  # Validation error

    def test_get_current_user(self, client, operator_token):
        """GET /api/v1/auth/me should return current user info."""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {operator_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "operator"


class TestOperatorEndpoints:
    """Test operator-only API endpoints."""

    def test_upload_tender_requires_auth(self, client):
        """POST /api/v1/tenders without auth should return 401."""
        response = client.post("/api/v1/tenders", json={"name": "Test"})
        assert response.status_code == 401

    def test_upload_tender_with_auth(self, client, operator_token):
        """POST /api/v1/tenders with operator auth should succeed."""
        response = client.post(
            "/api/v1/tenders",
            headers={"Authorization": f"Bearer {operator_token}"},
            json={
                "name": "Test Tender",
                "department": "CRPF",
                "estimated_cost": 185000000,
            },
        )
        assert response.status_code in (200, 201)

    def test_contractor_cannot_access_operator_endpoints(self, client, contractor_token):
        """Contractor token should not access operator endpoints."""
        response = client.post(
            "/api/v1/tenders",
            headers={"Authorization": f"Bearer {contractor_token}"},
            json={"name": "Test"},
        )
        assert response.status_code == 403

    def test_get_evaluations(self, client, operator_token):
        """GET /api/v1/evaluations should return list for operators."""
        response = client.get(
            "/api/v1/evaluations",
            headers={"Authorization": f"Bearer {operator_token}"},
        )
        assert response.status_code == 200

    def test_get_review_queue(self, client, operator_token):
        """GET /api/v1/reviews should return review queue items."""
        response = client.get(
            "/api/v1/reviews",
            headers={"Authorization": f"Bearer {operator_token}"},
        )
        assert response.status_code == 200

    def test_get_audit_trail(self, client, operator_token):
        """GET /api/v1/audit should return audit log entries."""
        response = client.get(
            "/api/v1/audit",
            headers={"Authorization": f"Bearer {operator_token}"},
        )
        assert response.status_code == 200


class TestContractorEndpoints:
    """Test contractor-only API endpoints."""

    def test_get_available_tenders(self, client, contractor_token):
        """GET /api/v1/contractor/tenders should return available tenders."""
        response = client.get(
            "/api/v1/contractor/tenders",
            headers={"Authorization": f"Bearer {contractor_token}"},
        )
        assert response.status_code == 200

    def test_submit_bid(self, client, contractor_token):
        """POST /api/v1/contractor/submissions should accept bid submission."""
        response = client.post(
            "/api/v1/contractor/submissions",
            headers={"Authorization": f"Bearer {contractor_token}"},
            json={"tender_id": "1", "documents": []},
        )
        assert response.status_code in (200, 201)

    def test_get_own_submissions(self, client, contractor_token):
        """GET /api/v1/contractor/submissions should return own submissions."""
        response = client.get(
            "/api/v1/contractor/submissions",
            headers={"Authorization": f"Bearer {contractor_token}"},
        )
        assert response.status_code == 200

    def test_get_performance_score(self, client, contractor_token):
        """GET /api/v1/contractor/performance should return own score."""
        response = client.get(
            "/api/v1/contractor/performance",
            headers={"Authorization": f"Bearer {contractor_token}"},
        )
        assert response.status_code == 200

    def test_operator_cannot_access_contractor_endpoints(self, client, operator_token):
        """Operator token should not access contractor-specific endpoints."""
        response = client.get(
            "/api/v1/contractor/submissions",
            headers={"Authorization": f"Bearer {operator_token}"},
        )
        assert response.status_code == 403


# ─── Fixtures for API tests ──────────────────────────────────────────────────

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    from fastapi.testclient import TestClient
    from app.main import app

    return TestClient(app)


@pytest.fixture
def operator_token(client) -> str:
    """Get an operator authentication token."""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "officer@crpf.gov.in", "password": "demo1234", "role": "operator"},
    )
    return response.json()["token"]


@pytest.fixture
def contractor_token(client) -> str:
    """Get a contractor authentication token."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "rajendra@constructions.co.in",
            "password": "demo1234",
            "role": "contractor",
        },
    )
    return response.json()["token"]
