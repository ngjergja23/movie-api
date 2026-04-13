# isort: skip_file
#  =============================================================
#           Registar svih ORM modela
# =============================================================
# Ovdje importiramo Base i sve modele na jedno mjesto.
#
#   1. Alembic čita Base.metadata da bi znao koje tablice postoje
#   2. Centralni import — umjesto:
#        from app.models.club import Club
#        from app.models.user import User
#      možemo pisati:
#        from app.models import Club, User
#   3. Osiguravamo da su svi modeli "registrirani" u Base.metadata
#      prije nego Alembic pokuša generirati migraciju
#
# VAŽNO: svaki novi model MORA biti importiran ovdje,
# inače ga Alembic neće vidjeti pri autogenerate!
# =============================================================

from app.core.database import Base
from app.models.user import User
from app.models.movie import Movie
from app.models.watchlist import Watchlist
from app.models.review import Review


# __all__ osigurava da Alembic i drugi moduli vide sve modele na jednom mjestu
__all__ = ["Base", "User", "Movie", "Watchlist", "Review"]
