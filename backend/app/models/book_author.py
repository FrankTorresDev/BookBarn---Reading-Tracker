from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class BookAuthor(Base):
    __tablename__ = "book_authors"

    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("books.book_id"),
        primary_key=True
    )

    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("authors.author_id"),
        primary_key=True
    )

    book: Mapped["Book"] = relationship(
        back_populates="book_authors"
    )

    author: Mapped["Author"] = relationship(
        back_populates="book_authors"
    )