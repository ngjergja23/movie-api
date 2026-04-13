# =============================================================
#           User ORM model
# =============================================================
# Korisnik sustava — može biti admin ili user.
#
# Role:
#   "admin" — upravlja katalogom filmova, vidi sve filmove
#   "user"  — prati filmove i ostavlja recenzije, vidi samo svoje filmove
#
# Dizajnerske odluke:
#   - role je String (ne Enum) — jednostavnije za početak,
#     validacija se radi u Pydantic schema sloju
#   - email je UNIQUE: sprječava duplicirane loginove i
#     štiti od race conditiona pri registraciji
#   - password_hash: NIKAD ne spremamo lozinku u čistom tekstu!
# =============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.review import Review  # izbjeci circular import za type hint
    from app.models.watchlist import Watchlist


class User(Base):
    """
    Korisnik sustava (admin ili običan user).

    Role:
      "admin" - upravlja katalogom filmova
      "user"  - prati filmove i ostavlja recenzije
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), default="user", nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)

    # relacije
    watchlist_items: Mapped[list[Watchlist]] = relationship(back_populates="user")
    reviews: Mapped[list[Review]] = relationship(back_populates="user")
