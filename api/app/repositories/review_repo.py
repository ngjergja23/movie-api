from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.review import Review


async def get_by_user_and_movie(
    db: AsyncSession, user_id: int, movie_id: int
) -> Review | None:
    """Traži postojeći review za datog korisnika i film."""
    stmt = select(Review).where(Review.user_id == user_id, Review.movie_id == movie_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def create(db: AsyncSession, user_id: int, obj_in: dict) -> Review:
    new_review = Review(user_id=user_id, **obj_in)
    db.add(new_review)
    await db.flush()
    await db.refresh(new_review)
    return new_review
