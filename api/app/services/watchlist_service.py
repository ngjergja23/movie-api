# =============================================================
#           Poslovna logika za watchlist
# =============================================================
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.repositories import watchlist_repo
from app.schemas.watchlist import WatchlistCreate


async def add_to_watchlist(db: AsyncSession, user_id: int, schema: WatchlistCreate):
    # 1. Poslovna logika (provjera duplikata)
    existing = await watchlist_repo.get_by_user_and_movie(db, user_id, schema.movie_id)
    if existing:
        # Ovo baca grešku, a get_db u deps.py automatski radi ROLLBACK
        raise AppError("bad_request", "Film je već na listi", 400)

    # 2. Ako je sve OK, samo pozovi repo
    return await watchlist_repo.create(
        db, user_id=user_id, movie_id=schema.movie_id, status=schema.status
    )


async def get_my_watchlist(db: AsyncSession, user_id: int):
    return await watchlist_repo.get_all_for_user(db, user_id)


async def update_item_status(
    db: AsyncSession, user_id: int, movie_id: int, new_status: str
):
    # 1. Dohvati watchlist item
    watchlist_item = await watchlist_repo.get_by_user_and_movie(db, user_id, movie_id)
    if not watchlist_item:
        raise AppError("not_found", "Film nije pronađen na vašoj listi", 404)

    # 2. Ažuriraj status
    return await watchlist_repo.update_status(db, watchlist_item, new_status)
