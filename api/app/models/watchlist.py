# =============================================================
#           Watchlist ORM model
# =============================================================
#
# Veza između korisnika i filmova koje prate.
# Status može biti "to_watch" ili "watched".
# =============================================================
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie
    from app.models.user import User


class Watchlist(Base):
    """
    Asocijacijski model koji povezuje korisnika i film.

    Statusi:
      "to_watch" - korisnik planira pogledati film
      "watched"  - korisnik je pogledao film (uvjet za Review!)
    """

    __tablename__ = "watchlists"

    id: Mapped[int] = mapped_column(primary_key=True)
    # "to_watch" ili "watched"
    status: Mapped[str] = mapped_column(String(20), default="to_watch", nullable=False)

    # strani ključevi
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), nullable=False)

    # ograničenje
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="unique_user_movie_watchlist"),
    )

    # relacije
    user: Mapped[User] = relationship(back_populates="watchlist_items")
    movie: Mapped[Movie] = relationship(back_populates="in_watchlists")
