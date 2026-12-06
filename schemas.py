from pydantic import BaseModel, Field


class DestinationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str = Field(..., min_length=5)
    location: str = Field(..., min_length=2, max_length=150)
    why_hidden: str = Field(..., min_length=5)
    image_url: str
    estimated_cost: int = Field(..., ge=100)
    duration_days: int = Field(..., ge=1, le=15)
    best_season: str
    distance: str
    nearby_attractions: str
    category_id: int
    popularity: float = Field(default=25.0, ge=0, le=100)
    crowd_level: float = Field(default=20.0, ge=0, le=100)
    uniqueness: float = Field(default=80.0, ge=0, le=100)
    accessibility: float = Field(default=75.0, ge=0, le=100)


class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=2, max_length=500)