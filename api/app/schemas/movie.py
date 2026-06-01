from pydantic import BaseModel, Field


class MovieBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    director: str = Field(..., min_length=1, max_length=255)
    year: int = Field(..., ge=1888, le=2100)


class MovieCreate(MovieBase):
    """Shema koju admin šalje (POST /movies/)."""

    pass


class MovieUpdate(BaseModel):
    """Shema za djelomično ažuriranje filma (PATCH /movies/{id}).

    Sva polja su opcionalna.
    """

    title: str | None = Field(default=None, min_length=1, max_length=255)
    director: str | None = Field(default=None, min_length=1, max_length=255)
    year: int | None = Field(default=None, ge=1888, le=2100)


class MovieResponse(MovieBase):
    """
    Shema koju API vraća (uključuje i ID iz baze).
    """

    id: int
    model_config = {"from_attributes": True}
