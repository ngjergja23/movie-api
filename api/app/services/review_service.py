from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.repositories import review_repo, watchlist_repo
from app.schemas.review import ReviewCreate


async def add_review(db: AsyncSession, user_id: int, schema: ReviewCreate):
    # 1. Provjera: Je li film uopće na listi i je li POGLEDAN?
    watchlist_item = await watchlist_repo.get_by_user_and_movie(
        db, user_id, schema.movie_id
    )

    if not watchlist_item:
        raise AppError(
            "bad_request", "Film mora biti na vašoj listi da biste ga recenzirali.", 400
        )

    if watchlist_item.status != "watched":
        raise AppError(
            "forbidden",
            "Morate pogledati film (status 'watched') prije recenzije.",
            403,
        )

    # 2. Kreiranje recenzije
    return await review_repo.create(db, user_id, schema.model_dump())
