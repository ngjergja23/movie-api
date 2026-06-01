import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Kreiraj test korisnika za auth testove."""
    user = User(
        email="testuser@example.com",
        password_hash=hash_password("SecurePassword123"),
        role="user",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def test_admin(db_session: AsyncSession) -> User:
    """Kreiraj test admin korisnika."""
    admin = User(
        email="admin@example.com",
        password_hash=hash_password("AdminPassword123"),
        role="admin",
        is_active=True,
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin


class TestLoginHappyPath:
    """Login uspješan — Happy path"""

    async def test_login_success(self, client, test_user):
        """Test: Login s valjanim kredencijama vraća tokene"""
        response = client.post(
            "/auth/login",
            json={"email": "testuser@example.com", "password": "SecurePassword123"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["access_token"]
        assert data["refresh_token"]

    async def test_login_admin(self, client, test_admin):
        """Test: Admin login"""
        response = client.post(
            "/auth/login",
            json={"email": "admin@example.com", "password": "AdminPassword123"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data


class TestLoginRuleViolations:
    """Login odbijena — Prekršaj pravila"""

    async def test_login_invalid_email(self, client):
        """Test: Login s nepostoječim emailom daje 401"""
        response = client.post(
            "/auth/login",
            json={"email": "nonexistent@example.com", "password": "SomePassword123"},
        )

        assert response.status_code == 401
        data = response.json()
        assert data["code"] == "invalid_credentials"

    async def test_login_invalid_password(self, client, test_user):
        """Test: Login s pogrešnom lozinkom daje 401"""
        response = client.post(
            "/auth/login",
            json={"email": "testuser@example.com", "password": "WrongPassword123"},
        )

        assert response.status_code == 401
        data = response.json()
        assert data["code"] == "invalid_credentials"

    async def test_login_inactive_user(self, client, db_session: AsyncSession):
        """Test: Login neaktivnog korisnika daje 403"""
        inactive_user = User(
            email="inactive@example.com",
            password_hash=hash_password("InactivePassword123"),
            role="user",
            is_active=False,
        )
        db_session.add(inactive_user)
        await db_session.commit()

        response = client.post(
            "/auth/login",
            json={"email": "inactive@example.com", "password": "InactivePassword123"},
        )

        assert response.status_code == 403
        data = response.json()
        assert data["code"] == "invalid_credentials"


class TestAuthenticationBoundary:
    """Granični slučajevi — Boundary cases"""

    async def test_login_empty_email(self, client):
        """Test: Login s praznim emailom daje 422"""
        response = client.post(
            "/auth/login",
            json={"email": "", "password": "SomePassword123"},
        )

        assert response.status_code == 422

    async def test_login_empty_password(self, client, test_user):
        """Test: Login s praznom lozinkom daje 422"""
        response = client.post(
            "/auth/login",
            json={"email": "testuser@example.com", "password": ""},
        )

        assert response.status_code == 422

    async def test_login_missing_fields(self, client):
        """Test: Login bez svih polja daje 422"""
        response = client.post(
            "/auth/login",
            json={"email": "test@example.com"},
        )

        assert response.status_code == 422


class TestProtectedEndpoints:
    """Pristup bez tokena"""

    async def test_get_me_without_token(self, client):
        """Test: GET /auth/me bez tokena daje 401"""
        response = client.get("/auth/me")

        assert response.status_code == 401

    async def test_get_me_with_invalid_token(self, client):
        """Test: GET /auth/me s nevaljidim tokenom daje 401"""
        response = client.get(
            "/auth/me",
            headers={"Authorization": "Bearer invalid_token"},
        )

        assert response.status_code == 401

    async def test_get_me_with_valid_token(self, client, test_user):
        """Test: GET /auth/me s valjanim tokenom vraća korisnika"""
        login_response = client.post(
            "/auth/login",
            json={"email": "testuser@example.com", "password": "SecurePassword123"},
        )
        token = login_response.json()["access_token"]

        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "testuser@example.com"
        assert data["role"] == "user"


class TestRefreshToken:
    """Testovi refresh token operacija"""

    async def test_refresh_token_success(self, client, test_user):
        """Test: Refresh token s valjanim tokenom vraća nove tokene"""
        login_response = client.post(
            "/auth/login",
            json={"email": "testuser@example.com", "password": "SecurePassword123"},
        )
        refresh_token = login_response.json()["refresh_token"]

        response = client.post(
            "/auth/refresh",
            json={"refresh_token": refresh_token},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_refresh_token_invalid(self, client):
        """Test: Refresh s nevaljidim tokenom daje 401"""
        response = client.post(
            "/auth/refresh",
            json={"refresh_token": "invalid_token"},
        )

        assert response.status_code == 401
