from pydantic import BaseModel


class MovieResponse(BaseModel):
    id: int
    title: str
    year: int
    director: str | None = None

    model_config = {"from_attributes": True}  # Ovo omogućuje rad s ORM objektima
