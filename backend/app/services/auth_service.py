"""Authentication Service (Dummy/Prototype).

Accepts any credentials. Role is determined by the login tab selected.
No real password validation. Demo credentials are pre-configured.
"""

import uuid
from dataclasses import dataclass
from typing import Optional


@dataclass
class UserInfo:
    """User information."""

    name: str
    email: str
    role: str
    department: Optional[str] = None
    company: Optional[str] = None


@dataclass
class AuthResult:
    """Authentication result."""

    is_authenticated: bool
    role: str
    user: UserInfo
    token: str


# Demo user profiles
_DEMO_PROFILES = {
    "operator": {
        "officer@crpf.gov.in": UserInfo(
            name="Priya Sharma",
            email="officer@crpf.gov.in",
            role="operator",
            department="CRPF - Procurement Division",
        ),
    },
    "contractor": {
        "rajendra@constructions.co.in": UserInfo(
            name="Rajendra Kumar",
            email="rajendra@constructions.co.in",
            role="contractor",
            company="Rajendra Construction Pvt. Ltd.",
        ),
    },
}

# Default profiles for unknown emails
_DEFAULT_PROFILES = {
    "operator": UserInfo(
        name="Priya Sharma",
        email="officer@crpf.gov.in",
        role="operator",
        department="CRPF - Procurement Division",
    ),
    "contractor": UserInfo(
        name="Rajendra Kumar",
        email="rajendra@constructions.co.in",
        role="contractor",
        company="Rajendra Construction Pvt. Ltd.",
    ),
}

# In-memory token store (prototype only)
_active_tokens: dict[str, UserInfo] = {}


def authenticate(email: str, password: str, role: str) -> AuthResult:
    """Authenticate a user (dummy - accepts any credentials).

    Args:
        email: User email (any value accepted).
        password: User password (any value accepted).
        role: 'operator' or 'contractor'.

    Returns:
        AuthResult with token and user info.

    Raises:
        ValueError: If role is not 'operator' or 'contractor'.
    """
    if role not in ("operator", "contractor"):
        raise ValueError(f"Invalid role: '{role}'. Must be 'operator' or 'contractor'.")

    # Look up demo profile or use default
    role_profiles = _DEMO_PROFILES.get(role, {})
    user = role_profiles.get(email, _DEFAULT_PROFILES[role])

    # If custom email, create a user with that email but default name
    if email not in role_profiles:
        user = UserInfo(
            name=user.name,
            email=email,
            role=role,
            department=user.department,
            company=user.company,
        )

    # Generate token
    token = str(uuid.uuid4())
    _active_tokens[token] = user

    return AuthResult(
        is_authenticated=True,
        role=role,
        user=user,
        token=token,
    )


def get_current_user(token: str) -> Optional[UserInfo]:
    """Get user info from a token.

    Args:
        token: The authentication token.

    Returns:
        UserInfo if token is valid, None otherwise.
    """
    return _active_tokens.get(token)


def logout(token: str) -> None:
    """Invalidate a token.

    Args:
        token: The token to invalidate.
    """
    _active_tokens.pop(token, None)
