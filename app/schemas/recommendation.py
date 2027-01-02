
from pydantic import BaseModel, Field, ConfigDict


class RecommendationRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    query: str = Field(min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)


class ProductResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    product_id: str = ""
    title: str = ""
    brand: str = ""
    category: str = ""
    price: float | None = None
    rating: float | None = None
    rating_count: int | None = None
    image_url: str = ""
    product_text: str = ""
    distance: float | None = None


class RecommendationResponse(BaseModel):
    session_id: str
    query: str
    answer: str
    products: list[ProductResponse]
    conversation_turns: int
