from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.author import AuthorResponse


class BookBase(BaseModel):
    title: str
    open_library_id: str
    publication_year: int | None = None
    genre: str | None = None
    description: str | None = None
    page_count: int | None = None
    isbn: str | None = None
    cover_url: str | None = None


class BookResponse(BookBase):
    book_id: int
    created_at: datetime

    authors: list[AuthorResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)


class BookSearchResult(BookBase):
    author_names: list[str] = Field(
        default_factory=list
    )
    
class AuthorMetadata(BaseModel):
    open_library_id: str
    name: str


class BookDetails(BookBase):
    authors: list[AuthorMetadata] = Field(
        default_factory=list
    )


class BookImport(BaseModel):
    open_library_id: str = Field(
        pattern=r"^OL\d+M$"
    )