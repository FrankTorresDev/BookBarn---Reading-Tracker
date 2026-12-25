from datetime import datetime, date
from enum import Enum

from sqlalchemy import (
    Integer,
    SmallInteger,
    Text,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Enum as SQLEnum,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ReadingStatus(str, Enum):
    WANT_TO_READ = "want_to_read"
    CURRENTLY_READING = "currently_reading"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class UserBook(Base):
    __tablename__ = "user_books"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "book_id",
            name="uq_user_book"
        ),
        CheckConstraint(
            "rating BETWEEN 1 AND 5",
            name="ck_rating_range"
        ),
        CheckConstraint(
            "current_page >= 0",
            name="ck_current_page"
        ),
    )

    user_book_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("books.book_id"),
        nullable=False
    )

    status: Mapped[ReadingStatus] = mapped_column(
        SQLEnum(
            ReadingStatus,
            name="reading_status",
            values_callable=lambda enum: [
                member.value for member in enum
            ]
        ),
        nullable=False,
        server_default=ReadingStatus.WANT_TO_READ.value
    )

    current_page: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )

    rating: Mapped[int | None] = mapped_column(
        SmallInteger, nullable=True
    )

    review: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    date_started: Mapped[date | None] = mapped_column(
        Date, nullable=True
    )

    date_finished: Mapped[date | None] = mapped_column(
        Date, nullable=True
    )

    date_added: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="user_books"
    )

    book: Mapped["Book"] = relationship(
        back_populates="user_books"
    )