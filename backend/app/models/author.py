from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Author(Base):
    __tablename__ = "authors"

    author_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    open_library_id: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True
    )

    name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    book_authors: Mapped[list["BookAuthor"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan"
    )