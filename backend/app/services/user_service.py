from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.user import UserCreate

from app.core.security import (
    hash_password,
    verify_password
)


class UserAlreadyExistsError(Exception):
    pass


# Used to reduce timing differences when an account
# does not exist during authentication.
DUMMY_PASSWORD_HASH = hash_password(
    "dummy-password-not-used-for-login"
)


def get_user_by_id(
    db: Session,
    user_id: int
) -> User | None:

    return db.get(User, user_id)


def get_user_by_email(
    db: Session,
    email: str
) -> User | None:

    statement = select(User).where(
        func.lower(User.email) == email.lower()
    )

    return db.scalar(statement)


def get_user_by_username(
    db: Session,
    username: str
) -> User | None:

    statement = select(User).where(
        User.username == username
    )

    return db.scalar(statement)


def create_user(
    db: Session,
    data: UserCreate
) -> User:

    email = str(data.email).lower()

    if get_user_by_email(db, email):
        raise UserAlreadyExistsError(
            "Email is already registered."
        )

    if get_user_by_username(db, data.username):
        raise UserAlreadyExistsError(
            "Username is already taken."
        )

    user = User(
        username=data.username,
        email=email,
        first_name=data.first_name,
        last_name=data.last_name,
        password_hash=hash_password(data.password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    except IntegrityError as exc:
        db.rollback()

        if (
            get_user_by_email(db, email)
            or get_user_by_username(db, data.username)
        ):
            raise UserAlreadyExistsError(
                "Username or email is already registered."
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    user = get_user_by_email(db, email)

    if user is None:
        verify_password(password, DUMMY_PASSWORD_HASH)
        return None

    if not verify_password(
        password,
        user.password_hash
    ):
        return None

    return user