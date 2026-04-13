from pydantic import BaseModel


class MovieOut(BaseModel):
    id: int
    title: str
    year: int
    director: str | None = None

    class Config:
        from_attributes = True  # Ovo omogućuje rad s ORM objektima
