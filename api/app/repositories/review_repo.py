from sqlalchemy.ext.asyncio import AsyncSession

from app.models.review import Review


async def create(db: AsyncSession, user_id: int, obj_in: dict) -> Review:
    new_review = Review(user_id=user_id, **obj_in)
    db.add(new_review)
    await db.flush()
    await db.refresh(new_review)
    return new_review
