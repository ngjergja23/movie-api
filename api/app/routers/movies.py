from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, requires_role
from app.schemas.movie import MovieCreate, MovieResponse, MovieUpdate
from app.services import movie_service

router = APIRouter()


@router.get("/", response_model=list[MovieResponse])
async def get_movies(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
):
    """Vraća listu svih filmova."""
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


@router.post("/", response_model=MovieResponse, status_code=201)
async def create_movie(
    schema: MovieCreate,
    db: AsyncSession = Depends(get_db),
    current_admin=Depends(requires_role("admin")),
):
    """Stvara novi film u bazi."""
    return await movie_service.create_movie(db, schema)


@router.patch("/{movie_id}", response_model=MovieResponse)
async def update_movie(
    movie_id: int,
    schema: MovieUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin=Depends(requires_role("admin")),
):
    """Ažurira postojeći film."""
    movie = await movie_service.update_movie(db, movie_id, schema)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.delete("/{movie_id}", status_code=204)
async def delete_movie(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin=Depends(requires_role("admin")),
):
    """Briše film iz baze."""
    movie = await movie_service.get_movie(db, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    await movie_service.delete_movie(db, movie_id)

    # status 204 znači "No Content" - uspješno obrisano, nema što vratiti
    return None
