from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie


async def get_all(db: AsyncSession, limit: int, offset: int):
    """Izvršava čisti upit prema bazi."""
    stmt = select(Movie).limit(limit).offset(offset)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_by_id(db: AsyncSession, movie_id: int):
    """Dohvaća jedan zapis po ID-u."""
    result = await db.execute(select(Movie).where(Movie.id == movie_id))
    return result.scalar_one_or_none()


async def create(db: AsyncSession, movie: Movie) -> Movie:
    """Dodaje novi zapis u bazu."""
    db.add(movie)
    await db.flush()
    return movie
