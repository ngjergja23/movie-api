from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.repositories import movie_repo
from app.schemas.movie import MovieCreate, MovieUpdate


async def list_movies(db: AsyncSession, limit: int, offset: int):
    """
    Ovdje bi išla poslovna logika (npr. filtriranje,
    dodatni izračuni, provjera prava pristupa).
    """
    return await movie_repo.get_all(db, limit=limit, offset=offset)


async def get_movie(db: AsyncSession, movie_id: int):
    """Dohvaća jedan film po ID-u."""
    return await movie_repo.get_by_id(db, movie_id)


async def create_movie(db: AsyncSession, schema: MovieCreate) -> Movie:
    new_movie = Movie(
        title=schema.title,
        director=schema.director,
        year=schema.year,
    )
    return await movie_repo.create(db, new_movie)


async def update_movie(db: AsyncSession, movie_id: int, schema: MovieUpdate):
    return await movie_repo.update(db, movie_id, schema)


async def delete_movie(db: AsyncSession, movie_id: int):
    """Izvršava brisanje filma iz baze po ID-u."""
    return await movie_repo.delete(db, movie_id)
