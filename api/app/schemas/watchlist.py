# =============================================================
#           Pydantic scheme za watchlist
# =============================================================

from enum import Enum

from pydantic import BaseModel, ConfigDict

from app.schemas.movie import MovieResponse


class WatchlistStatus(str, Enum):
    TO_WATCH = "to_watch"
    WATCHED = "watched"


class WatchlistBase(BaseModel):
    movie_id: int
    status: WatchlistStatus = WatchlistStatus.TO_WATCH


class WatchlistCreate(WatchlistBase):
    """Shema za POST /watchlist/"""

    pass


class WatchlistUpdate(BaseModel):
    """Shema za PATCH /watchlist/{movie_id} - npr. kad korisnik pogleda film."""

    status: WatchlistStatus


class WatchlistResponse(BaseModel):
    """
    Shema koja se vraća korisniku.
    Uključuje i objekt 'movie' zahvaljujući joinedload-u u repozitoriju.
    """

    id: int
    user_id: int
    movie_id: int
    status: WatchlistStatus

    # da se u listi odmah vidi naslov i direktor filma:
    movie: MovieResponse | None = None

    model_config = ConfigDict(from_attributes=True)
