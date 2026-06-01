import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.movie import Movie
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


@pytest.fixture
async def test_movie(db_session: AsyncSession) -> Movie:
    """Kreiraj test film."""
    movie = Movie(
        title="Test Movie",
        director="Test Director",
        year=2024,
    )
    db_session.add(movie)
    await db_session.commit()
    await db_session.refresh(movie)
    return movie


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


class TestMovieListingHappyPath:
    """Film — listanje svih filmova"""

    async def test_list_movies_anonymous(self, client, test_movie):
        """Test: Anoniman korisnik može listate sve filmove"""
        response = client.get("/movies/")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_list_movies_with_pagination(self, client, test_movie):
        """Test: Paginacija radi"""
        response = client.get(
            "/movies/",
            params={"limit": 10, "offset": 0},
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_get_single_movie(self, client, test_movie):
        """Test: Dohvaćanje pojednog filma"""
        response = client.get(f"/movies/{test_movie.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_movie.id
        assert data["title"] == "Test Movie"


class TestMovieManipulationRole:
    """Role — admin smije krirati/mijenjati filmove, user ne smije"""

    async def test_admin_can_create_movie(self, client, test_admin):
        """Test: Admin može krirati film"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/movies/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": "New Movie",
                "director": "New Director",
                "year": 2024,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Movie"

    async def test_user_cannot_create_movie(self, client, test_user):
        """Test: User ne može krirati film (daje 403)"""
        token = get_user_token(client, test_user)

        response = client.post(
            "/movies/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": "Unauthorized Movie",
                "director": "Some Director",
                "year": 2024,
            },
        )

        assert response.status_code == 403

    async def test_anonymous_cannot_create_movie(self, client):
        """Test: Anoniman korisnik ne može krirati film (daje 401)"""
        response = client.post(
            "/movies/",
            json={
                "title": "Unauthorized Movie",
                "director": "Some Director",
                "year": 2024,
            },
        )

        assert response.status_code == 401

    async def test_admin_can_update_movie(self, client, test_admin, test_movie):
        """Test: Admin može ažurirati film"""
        token = get_admin_token(client, test_admin)

        response = client.patch(
            f"/movies/{test_movie.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"title": "Updated Movie Title"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Movie Title"

    async def test_user_cannot_update_movie(self, client, test_user, test_movie):
        """Test: User ne može ažurirati film"""
        token = get_user_token(client, test_user)

        response = client.patch(
            f"/movies/{test_movie.id}",
            headers={"Authorization": f"Bearer {token}"},
            json={"title": "Unauthorized Update"},
        )

        assert response.status_code == 403

    async def test_admin_can_delete_movie(self, client, test_admin, test_movie):
        """Test: Admin može obrisati film"""
        token = get_admin_token(client, test_admin)

        response = client.delete(
            f"/movies/{test_movie.id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 204

    async def test_user_cannot_delete_movie(self, client, test_user, test_movie):
        """Test: User ne može obrisati film"""
        token = get_user_token(client, test_user)

        response = client.delete(
            f"/movies/{test_movie.id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 403


class TestMovieNotFound:
    """Testovi za nepostojeće filmove"""

    async def test_get_nonexistent_movie(self, client):
        """Test: Dohvaćanje nepostoječeg filma daje 404"""
        response = client.get("/movies/99999")

        assert response.status_code == 404

    async def test_update_nonexistent_movie(self, client, test_admin):
        """Test: Ažuriranje nepostoječeg filma daje 404"""
        token = get_admin_token(client, test_admin)

        response = client.patch(
            "/movies/99999",
            headers={"Authorization": f"Bearer {token}"},
            json={"title": "Updated"},
        )

        assert response.status_code == 404

    async def test_delete_nonexistent_movie(self, client, test_admin):
        """Test: Brisanje nepostoječeg filma daje 404"""
        token = get_admin_token(client, test_admin)

        response = client.delete(
            "/movies/99999",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 404


class TestMovieValidation:
    """Validacija — krivi input daje 422"""

    async def test_create_movie_missing_title(self, client, test_admin):
        """Test: Film bez naslova daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/movies/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "director": "Some Director",
                "year": 2024,
            },
        )

        assert response.status_code == 422

    async def test_create_movie_invalid_year(self, client, test_admin):
        """Test: Film s nevaljidim godinom (< 1888) daje 422"""
        token = get_admin_token(client, test_admin)

        response = client.post(
            "/movies/",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "title": "Movie",
                "director": "Some Director",
                "year": 1000,
            },
        )

        assert response.status_code == 422


class TestMoviePagination:
    """Boundary — paginacija"""

    async def test_invalid_limit(self, client):
        """Test: limit > 100 daje 422"""
        response = client.get(
            "/movies/",
            params={"limit": 101},
        )

        assert response.status_code == 422

    async def test_invalid_offset(self, client):
        """Test: offset < 0 daje 422"""
        response = client.get(
            "/movies/",
            params={"offset": -1},
        )

        assert response.status_code == 422

    async def test_zero_limit_default(self, client):
        """Test: Default limit radi bez parametra"""
        response = client.get("/movies/")

        assert response.status_code == 200
