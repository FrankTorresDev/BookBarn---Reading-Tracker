from typing import Annotated
from app.dependencies import get_current_user
from app.models.user import User

from fastapi import Depends, Path
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.database import get_db

from app.schemas.book import (
    BookDetails,
    BookImport,
    BookResponse
)

from app.services.open_library import (
    get_book_details,
    OpenLibraryNotFoundError
)

from app.services import book_service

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
        

@router.get(
    "/editions/{edition_id}",
    response_model=BookDetails
)
async def edition_details(
    edition_id: Annotated[
        str,
        Path(pattern=r"^OL\d+M$")
    ]
):

    try:
        return await get_book_details(edition_id)

    except OpenLibraryNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except OpenLibraryError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc
        
        
        
def find_existing_book(edition_id: str):
    from app.database import SessionLocal

    with SessionLocal() as db:

        book = book_service.get_book_by_open_library_id(
            db,
            edition_id
        )

        if book:
            return book_service.serialize_book(book)

        return None


def persist_book(details: BookDetails):
    from app.database import SessionLocal

    with SessionLocal() as db:

        book = book_service.import_book(db, details)

        return book_service.serialize_book(book)


@router.post(
    "/import",
    response_model=BookResponse
)
async def import_book(data: BookImport, current_user: User = Depends(get_current_user)):

    existing_book = await run_in_threadpool(
        find_existing_book,
        data.open_library_id
    )

    if existing_book:
        return existing_book

    try:
        details = await get_book_details(
            data.open_library_id
        )

    except OpenLibraryNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except OpenLibraryError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    return await run_in_threadpool(
        persist_book,
        details
    )
    
    
    
@router.get(
    "/{book_id}",
    response_model=BookResponse
)
def get_book(
    book_id: int,
    db: Session = Depends(get_db)
):

    book = book_service.get_book_by_id(
        db,
        book_id
    )

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found."
        )

    return book_service.serialize_book(book)