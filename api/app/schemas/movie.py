from pydantic import BaseModel, Field


class MovieBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    director: str = Field(..., min_length=1, max_length=255)
    year: int = Field(..., ge=1888, le=2100)


class MovieCreate(MovieBase):
    """
    Shema koju admin šalje (POST /movies/).
    Nasljeđuje MovieBase, pa sadrži sva polja iz nje.
    """

    pass


class MovieResponse(MovieBase):
    """
    Shema koju API vraća (uključuje i ID iz baze).
    """

    id: int
    model_config = {"from_attributes": True}
