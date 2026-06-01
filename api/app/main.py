# =============================================================
#           App factory i uključivanje routera
# =============================================================
#
# ulazna točka aplikacije, gdje se kreira FastAPI instanca i uključuju svi routeri


import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.errors import AppError, app_error_handler
from app.core.logging import setup_logging
from app.routers.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.movies import router as movies_router
from app.routers.review import router as review_router
from app.routers.users import router as users_router
from app.routers.watchlist import router as watchlist_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:

    # 1.
    setup_logging()  # Postavi globalnu konfiguraciju logiranja

    # 2.
    app = FastAPI(
        title="Movies API",
        version="1.0.0",
        description="A FastAPI application with SQLAlchemy and async support",
        docs_url=(
            "/docs" if settings.ENV == "dev" else None
        ),  # Sakrij Swagger UI u produkciji
        redoc_url=None,
    )

    # prije rutera CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 3.
    app.add_exception_handler(
        AppError, app_error_handler
    )  # Registriraj globalni handler za AppError

    # 4.
    app.include_router(
        router=health_router,
        prefix="/health",
        tags=["Health"],  # Ovo je za Swagger UI organizaciju
    )
    app.include_router(movies_router, prefix="/movies", tags=["Movies"])
    app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
    app.include_router(watchlist_router, prefix="/watchlist", tags=["Watchlist"])
    app.include_router(review_router, prefix="/reviews", tags=["Reviews"])
    app.include_router(users_router, prefix="/users", tags=["Users"])

    logger.info("Aplikacija kreirana (env=%s)", settings.ENV)
    return app


app = create_app()  # Kreiraj globalnu FastAPI instancu
