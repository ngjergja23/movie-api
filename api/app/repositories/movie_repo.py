from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.schemas.movie import MovieUpdate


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


async def update(db: AsyncSession, movie_id: int, schema: MovieUpdate) -> Movie | None:
    """Ažurira postojeći zapis u bazi."""
    movie = await get_by_id(db, movie_id)

    if not movie:
        return None
    # samo azuriraj polja koja su poslana u zahtjevu (koja nisu None)
    for field, value in schema.model_dump(exclude_none=True).items():
        setattr(movie, field, value)

    await db.flush()
    return movie


async def delete(db: AsyncSession, movie_id: int) -> bool:
    """Briše zapis iz baze po ID-u."""
    movie = await get_by_id(db, movie_id)

    if not movie:
        return False

    await db.delete(movie)
    await db.flush()
    return True
