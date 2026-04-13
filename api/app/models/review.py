# =============================================================
#           Review ORM model
# =============================================================
#
# Recenzija filma od strane korisnika.
# Korisnik može recenzirati film samo jednom
# Uvjet: Korisnik mora imati film na Watchlisti sa statusom 'watched'
# =============================================================
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.movie import Movie
    from app.models.user import User


class Review(Base):
    """
    Recenzija filma od strane korisnika.

    Korisnik može recenzirati film samo jednom
    Uvjet:  mora imati film na Watchlisti sa statusom 'watched'.
           da bi mogao ostaviti recenziju.
    Ocjena je integer (1-10), a komentar opcionalan tekst.
    """

    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    # ocjena i tekstualni komentar
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=True)  # Text za duže opise

    # strani ključevi
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), nullable=False)

    # ograničenja
    __table_args__ = (
        # osigurava da jedan korisnik može imati samo jednu recenziju po filmu
        UniqueConstraint("user_id", "movie_id", name="unique_user_movie_review"),
        # ocjena 1-10
        CheckConstraint("rating >= 1 AND rating <= 10", name="valid_rating_range"),
    )

    # relacije
    user: Mapped[User] = relationship(back_populates="reviews")
    movie: Mapped[Movie] = relationship(back_populates="reviews")
