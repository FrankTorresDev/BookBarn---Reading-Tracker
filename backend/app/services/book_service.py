from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.book import Book
from app.models.author import Author
from app.models.book_author import BookAuthor

from app.schemas.book import BookDetails, BookResponse
from app.schemas.author import AuthorResponse


def get_book_by_id(
    db: Session,
    book_id: int
) -> Book | None:

    return db.get(Book, book_id)


def get_book_by_open_library_id(
    db: Session,
    open_library_id: str
) -> Book | None:

    statement = select(Book).where(
        Book.open_library_id == open_library_id
    )

    return db.scalar(statement)


def import_book(
    db: Session,
    details: BookDetails
) -> Book:

    try:
        existing_book = get_book_by_open_library_id(
            db,
            details.open_library_id
        )

        if existing_book:
            return existing_book

        book = Book(
            **details.model_dump(exclude={"authors"})
        )

        db.add(book)
        db.flush()

        for author_data in details.authors:

            statement = select(Author).where(
                Author.open_library_id
                == author_data.open_library_id
            )

            author = db.scalar(statement)

            if author is None:

                author = Author(
                    open_library_id=author_data.open_library_id,
                    name=author_data.name
                )

                db.add(author)
                db.flush()

            association = BookAuthor(
                book_id=book.book_id,
                author_id=author.author_id
            )

            db.add(association)

        db.commit()
        db.refresh(book)

        return book

    except IntegrityError:
        db.rollback()

        existing_book = get_book_by_open_library_id(
            db,
            details.open_library_id
        )

        if existing_book:
            return existing_book

        raise

    except Exception:
        db.rollback()
        raise


def serialize_book(book: Book) -> BookResponse:

    response = BookResponse.model_validate(book)

    response.authors = [
        AuthorResponse.model_validate(link.author)
        for link in book.book_authors
    ]

    return response