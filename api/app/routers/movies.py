from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db
from app.schemas.movie import MovieResponse
from app.services import movie_service

router = APIRouter()


@router.get("/", response_model=list[MovieResponse])
async def get_movies(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Samo prosljeđujemo zahtjev servisu."""
    movies = await movie_service.list_movies(db, limit=limit, offset=offset)
    return movies


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int, db: AsyncSession = Depends(get_db)):
    """Dohvaća jedan film po ID-u."""
    movie = await movie_service.get_movie(db, movie_id)

    if not movie:
        raise HTTPException(
            status_code=404, detail=f"Movie with ID: {movie_id} not found"
        )
    return movie
