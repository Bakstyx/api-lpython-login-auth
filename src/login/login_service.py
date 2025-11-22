from typing import Generator

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.initializator import db_proyect, logger
from src.login.login_schemas import (
    UserLogin,
    UserLoginResponse,
)
from src.users.user_crud import get_user_by_email
from src.login.login_crud import login_user
from src.utils.auth import create_access_token


router = APIRouter(prefix="/login", tags=["login"])


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a DB session and ensures it is closed."""
    session_local = db_proyect.get_sessionmaker()
    db = session_local()
    try:
        yield db
    finally:
        db.close()


@router.post("/login_user", response_model=UserLoginResponse, status_code=status.HTTP_200_OK)
def get_user_login(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login a user and return the user data.

    This function opens a single DB session for the request and passes it
    to the helper functions to avoid creating multiple sessions.
    """
    # validate mail
    user = get_user_by_email(db=db, user_email=user_data.email)
    if user is None:
        logger.warning(f"User {user_data.email} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    logger.info(f"User {user_data.email} found")
    if not getattr(user, "is_active", False):
        logger.warning(f"User {user_data.email} is inactive")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )

    user = login_user(db=db, email=user_data.email, password=user_data.password)
    if user:
        logger.info(f"User {user_data.email} logged in")
        # create access token
        token_payload = {"sub": user.email}
        access_token = create_access_token(token_payload)
        return {"message": "User logged in", "user": user, "access_token": access_token}

    logger.error(f"Login failed for {user_data.email}")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


