from fastapi import APIRouter, HTTPException, Query

from app.schemas.book import BookSearchResult
from app.services.open_library import (
    search_books,
    OpenLibraryError
)


router = APIRouter(
    prefix="/api/books",
    tags=["Books"]
)


@router.get(
    "/search",
    response_model=list[BookSearchResult]
)
async def search(
    q: str = Query(min_length=1, max_length=200),
    limit: int = Query(default=10, ge=1, le=20),
    page: int = Query(default=1, ge=1)
):

    if not q.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be blank."
        )

    try:
        return await search_books(
            query=q.strip(),
            limit=limit,
            page=page
        )

    except OpenLibraryError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc