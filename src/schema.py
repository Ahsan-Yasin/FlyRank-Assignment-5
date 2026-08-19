"""Stage 4: the shape of a finished record. Anything that doesn't fit gets
set aside into errors.json instead of being stored."""
from typing import Optional

from pydantic import BaseModel, HttpUrl, field_validator


class BookRecord(BaseModel):
    title: str
    product_url: HttpUrl          # canonical identity for this record
    price_gbp: float
    price_text: str
    in_stock: bool
    availability_text: str
    rating_text: Optional[str] = None
    description: Optional[str] = None
    source_page: HttpUrl
    fetched_at: str

    @field_validator("price_gbp")
    @classmethod
    def price_must_be_sane(cls, v):
        if v < 0:
            raise ValueError("price_gbp must not be negative")
        return v

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v):
        if not v or not v.strip():
            raise ValueError("title is missing or blank")
        return v
