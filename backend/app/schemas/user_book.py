from datetime import date, datetime

from pydantic import BaseModel, Field, ConfigDict

from app.models.user_book import ReadingStatus
from app.schemas.book import BookResponse


class UserBookCreate(BaseModel):
    open_library_id: str = Field(
        min_length=1, max_length=50
    )

    status: ReadingStatus = ReadingStatus.WANT_TO_READ


class UserBookUpdate(BaseModel):
    status: ReadingStatus | None = None
    current_page: int | None = Field(default=None, ge=0)
    rating: int | None = Field(default=None, ge=1, le=5)
    review: str | None = Field(default=None, max_length=10000)
    date_started: date | None = None
    date_finished: date | None = None


class UserBookResponse(BaseModel):
    user_book_id: int
    user_id: int
    book_id: int
    status: ReadingStatus
    current_page: int
    rating: int | None
    review: str | None
    date_started: date | None
    date_finished: date | None
    date_added: datetime
    updated_at: datetime

    book: BookResponse

    model_config = ConfigDict(from_attributes=True)