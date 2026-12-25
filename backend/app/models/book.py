from datetime import datetime

from sqlalchemy import String, Integer, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Book(Base):
    __tablename__ = "books"

    book_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    publication_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    genre: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    page_count: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    isbn: Mapped[str | None] = mapped_column(
        String(13), nullable=True
    )

    open_library_id: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True
    )

    cover_url: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user_books: Mapped[list["UserBook"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan"
    )

    book_authors: Mapped[list["BookAuthor"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan"
    )