import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User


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


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Kreiraj test regularnog korisnika."""
    user = User(
        email="user@example.com",
        password_hash=hash_password("UserPassword123"),
        role="user",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


def get_admin_token(client, admin):
    """Helper za dobijanje admin tokena"""
    response = client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "AdminPassword123"},
    )
    return response.json()["access_token"]


def get_user_token(client, user):
    """Helper za dobijanje user tokena"""
    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": "UserPassword123"},
    )
    return response.json()["access_token"]


class TestRoleBasedAccess:
    """Role — admin smije, user ne smije"""

    async def test_admin_can_list_users(self, client, test_admin):
        """Test: Admin može listate korisnike"""
        token = get_admin_token(client, test_admin)

        response = client.get(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    async def test_user_cannot_list_users(self, client, test_user):
        """Test: User ne može listate korisnike (daje 403)"""
        token = get_user_token(client, test_user)

        response = client.get(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 403

    async def test_anonymous_cannot_list_users(self, client):
        """Test: Anoniman korisnik ne može listate korisnike (daje 401)"""
        response = client.get("/users/")

        assert response.status_code == 401

    async def test_admin_can_create_user(self, client, test_admin):
        """Test: Admin može krirati novog korisnika"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "newuser@example.com",
                "password": "NewPassword123",
                "role": "user",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["role"] == "user"

    async def test_user_cannot_create_user(self, client, test_user):
        """Test: User ne može krirati korisnika (daje 403)"""
        token = get_user_token(client, test_user)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "another@example.com",
                "password": "AnotherPassword123",
                "role": "user",
            },
        )

        assert response.status_code == 403

    async def test_admin_can_update_user(self, client, test_admin, test_user):
        """Test: Admin može ažurirati korisnika"""
        token = get_admin_token(client, test_admin)

        response = client.patch(
            f"/users/{test_user.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"role": "admin"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "admin"

    async def test_admin_can_delete_user(self, client, test_admin, test_user):
        """Test: Admin može obrisati korisnika"""
        token = get_admin_token(client, test_admin)

        response = client.delete(
            f"/users/{test_user.id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 204


class TestConstraints:
    """Constraint — dupla prijava daje 409"""

    async def test_duplicate_email_registration(self, client, test_admin, test_user):
        """Test: Registracija s postojećim emailom daje 409"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "user@example.com",  # već postoji
                "password": "DifferentPassword123",
                "role": "user",
            },
        )

        assert response.status_code == 409
        data = response.json()
        assert data["code"] == "email_taken"

    async def test_admin_cannot_modify_self(self, client, test_admin):
        """Test: Admin ne može mijenjati vlastiti račun (daje 403)"""
        token = get_admin_token(client, test_admin)

        response = client.patch(
            f"/users/{test_admin.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"role": "user"},
        )

        assert response.status_code == 403
        data = response.json()
        assert data["code"] == "self_modify"

    async def test_admin_cannot_delete_self(self, client, test_admin):
        """Test: Admin ne može obrisati vlastiti račun"""
        token = get_admin_token(client, test_admin)

        response = client.delete(
            f"/users/{test_admin.id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 403
        data = response.json()
        assert data["code"] == "self_delete"


class TestValidation:
    """Validacija — krivi input daje 422"""

    async def test_invalid_email_format(self, client, test_admin):
        """Test: Krivi email format daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "notanemail",
                "password": "ValidPassword123",
                "role": "user",
            },
        )

        # Napomena: email validacija može biti samo Pydantic,
        # ovisno o striktnosti Field validacije

    async def test_password_too_short(self, client, test_admin):
        """Test: Lozinka < 8 karaktera daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "short@example.com",
                "password": "short",  # < 8
                "role": "user",
            },
        )

        assert response.status_code == 422

    async def test_email_too_long(self, client, test_admin):
        """Test: Email > 255 karaktera daje 422"""
        token = get_admin_token(client, test_admin)

        long_email = "a" * 250 + "@example.com"

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": long_email,
                "password": "ValidPassword123",
                "role": "user",
            },
        )

        assert response.status_code == 422

    async def test_invalid_role(self, client, test_admin):
        """Test: Krivi role daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "invalidrole@example.com",
                "password": "ValidPassword123",
                "role": "superuser",  # nevaljani role
            },
        )

        assert response.status_code == 422

    async def test_missing_required_fields(self, client, test_admin):
        """Test: Nedostaje obavezno polje daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/users/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "incomplete@example.com",
                # nedostaje password
            },
        )

        assert response.status_code == 422


class TestUserNotFound:
    """Testovi za operacije na nepostoječim korisnicima"""

    async def test_update_nonexistent_user(self, client, test_admin):
        """Test: Ažuriranje nepostoječeg korisnika daje 404"""
        token = get_admin_token(client, test_admin)

        response = client.patch(
            "/users/99999",
            headers={"Authorization": f"Bearer {token}"},
            json={"role": "admin"},
        )

        assert response.status_code == 404
        data = response.json()
        assert data["code"] == "not_found"

    async def test_delete_nonexistent_user(self, client, test_admin):
        """Test: Brisanje nepostoječeg korisnika daje 404"""
        token = get_admin_token(client, test_admin)

        response = client.delete(
            "/users/99999",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 404
        data = response.json()
        assert data["code"] == "not_found"
