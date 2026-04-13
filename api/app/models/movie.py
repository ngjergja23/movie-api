# =============================================================
#           Movie ORM model
# =============================================================
#
# Katalog filmova u sustavu.
# Admin ih dodaje, a obični korisnici ih stavljaju na watchlistu
# =============================================================
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:

    from app.models.review import Review
    from app.models.watchlist import Watchlist


class Movie(Base):
    """
    Katalog filmova u sustavu.

    Admin ih dodaje, a obični korisnici ih stavljaju na watchlistu.
    """

    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    director: Mapped[str] = mapped_column(String(255), nullable=True)

    # ograničenje
    __table_args__ = (
        # osigurava da ne možemo imati dva filma s istim naslovom i godinom
        UniqueConstraint("title", "year", name="unique_movie_title_year"),
        CheckConstraint("year >= 1888 AND year <= 2100", name="valid_movie_year"),
    )

    # relacije
    in_watchlists: Mapped[list[Watchlist]] = relationship(back_populates="movie")
    reviews: Mapped[list[Review]] = relationship(back_populates="movie")
