from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import movie_repo


async def list_movies(db: AsyncSession, limit: int, offset: int):
    """
    Ovdje bi išla poslovna logika (npr. filtriranje,
    dodatni izračuni, provjera prava pristupa).
    """
    return await movie_repo.get_all(db, limit=limit, offset=offset)


async def get_movie(db: AsyncSession, movie_id: int):
    """Dohvaća jedan film po ID-u."""
    return await movie_repo.get_by_id(db, movie_id)
