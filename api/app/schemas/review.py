from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    movie_id: int
    rating: int = Field(..., ge=1, le=10, description="Ocjena od 1 do 10")
    comment: str | None = None


class ReviewResponse(BaseModel):
    id: int
    user_id: int
    movie_id: int
    rating: int
    comment: str | None

    model_config = ConfigDict(from_attributes=True)
