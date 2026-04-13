# =============================================================
#           DB upiti za Watchlist model
# =============================================================
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.watchlist import Watchlist


async def get_by_user_and_movie(
    db: AsyncSession, user_id: int, movie_id: int
) -> Watchlist | None:
    stmt = select(Watchlist).where(
        Watchlist.user_id == user_id, Watchlist.movie_id == movie_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create(
    db: AsyncSession, user_id: int, movie_id: int, status: str
) -> Watchlist:
    """Kreira novi Watchlist item."""
    new_item = Watchlist(user_id=user_id, movie_id=movie_id, status=status)
    db.add(new_item)

    # flush() šalje podatke u bazu da dobijemo ID,
    # ali NE radi commit. Čeka commit iz get_db.
    await db.flush()
    # await db.refresh(new_item)
    stmt = (
        select(Watchlist)
        .options(joinedload(Watchlist.movie))
        .where(Watchlist.id == new_item.id)
    )
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_all_for_user(db: AsyncSession, user_id: int):
    stmt = (
        select(Watchlist)
        .options(joinedload(Watchlist.movie))
        .where(Watchlist.user_id == user_id)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_status(
    db: AsyncSession, watchlist_item: Watchlist, new_status: str
) -> Watchlist:
    """Ažurira status postojećeg Watchlist objekta."""
    watchlist_item.status = new_status
    await db.flush()  # Pošalji promjene u bazu da dobijemo ažurirani objekt
    stmt = (
        select(Watchlist)
        .options(joinedload(Watchlist.movie))
        .where(Watchlist.id == watchlist_item.id)
    )
    result = await db.execute(stmt)
    return result.scalar_one()
