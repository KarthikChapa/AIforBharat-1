"""Tests for Authentication (Dummy/Prototype).

Authentication in the prototype is intentionally simple:
- Any email + password is accepted
- Role is determined by which tab the user selects (operator/contractor)
- No real validation, no password hashing
- Demo credentials are pre-configured
"""

import pytest


class TestDummyAuth:
    """Test the dummy authentication system."""

    def test_operator_login_returns_operator_role(self):
        """Login with operator role should return operator session."""
        from app.services.auth_service import authenticate

        result = authenticate(
            email="officer@crpf.gov.in",
            password="demo1234",
            role="operator",
        )
        assert result.is_authenticated is True
        assert result.role == "operator"
        assert result.user.name == "Priya Sharma"
        assert result.user.department == "CRPF - Procurement Division"

    def test_contractor_login_returns_contractor_role(self):
        """Login with contractor role should return contractor session."""
        from app.services.auth_service import authenticate

        result = authenticate(
            email="rajendra@constructions.co.in",
            password="demo1234",
            role="contractor",
        )
        assert result.is_authenticated is True
        assert result.role == "contractor"
        assert result.user.name == "Rajendra Kumar"
        assert result.user.company == "Rajendra Construction Pvt. Ltd."

    def test_any_credentials_accepted(self):
        """Any email/password should be accepted (dummy auth)."""
        from app.services.auth_service import authenticate

        result = authenticate(
            email="random@email.com",
            password="anything",
            role="operator",
        )
        assert result.is_authenticated is True
        assert result.role == "operator"

    def test_login_returns_token(self):
        """Login should return a session token (even if dummy)."""
        from app.services.auth_service import authenticate

        result = authenticate(
            email="officer@crpf.gov.in",
            password="demo1234",
            role="operator",
        )
        assert result.token is not None
        assert len(result.token) > 0

    def test_invalid_role_rejected(self):
        """Invalid role (not operator/contractor) should be rejected."""
        from app.services.auth_service import authenticate

        with pytest.raises(ValueError, match="Invalid role"):
            authenticate(
                email="test@test.com",
                password="test",
                role="admin",  # Not a valid role
            )

    def test_get_current_user_from_token(self):
        """Should be able to retrieve user info from token."""
        from app.services.auth_service import authenticate, get_current_user

        auth_result = authenticate(
            email="officer@crpf.gov.in",
            password="demo1234",
            role="operator",
        )
        user = get_current_user(auth_result.token)
        assert user.role == "operator"
        assert user.email == "officer@crpf.gov.in"

    def test_logout_invalidates_token(self):
        """After logout, token should no longer be valid."""
        from app.services.auth_service import authenticate, logout, get_current_user

        auth_result = authenticate(
            email="officer@crpf.gov.in",
            password="demo1234",
            role="operator",
        )
        logout(auth_result.token)
        user = get_current_user(auth_result.token)
        assert user is None
