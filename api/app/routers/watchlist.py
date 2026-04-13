# =============================================================
#           Watchlist endpointi
# =============================================================

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.schemas.watchlist import WatchlistCreate, WatchlistResponse, WatchlistUpdate
from app.services import watchlist_service

router = APIRouter()


@router.post("/", response_model=WatchlistResponse)
async def add_movie(
    schema: WatchlistCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await watchlist_service.add_to_watchlist(db, current_user.id, schema)


@router.get("/", response_model=list[WatchlistResponse])
async def get_list(
    db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)
):
    return await watchlist_service.get_my_watchlist(db, current_user.id)


@router.patch("/{movie_id}", response_model=WatchlistResponse)
async def update_status(
    movie_id: int,
    schema: WatchlistUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return await watchlist_service.update_item_status(
        db, current_user.id, movie_id, new_status=schema.status
    )
