from datetime import datetime, timezone
from typing import Optional, cast

from sqlalchemy.orm import Session

from src.users.users_schemas import User
from src.utils.auth import verify_password


def login_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate a user and update last_login on success.

    - Uses the provided Session (no new sessions created).
    - Updates `last_login` with a UTC timestamp.
    - Commits the change and refreshes the instance.
    - Rolls back if an exception occurs.
    Returns the User on success, or None on failure.
    """
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None

    try:
        # user.password is a mapped attribute; cast to str for the typechecker
        stored_hashed = cast(str, user.password)
        if verify_password(password, stored_hashed):
            # store timezone-aware UTC timestamp; some models store date only
            now = datetime.now(timezone.utc)
            try:
                user.last_login = now  # type: ignore[assignment]
            except Exception:
                # fall back to date if model column expects a date
                user.last_login = now.date()  # type: ignore[assignment]
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
    except Exception:
        # ensure the session is not left in a broken state
        try:
            db.rollback()
        except Exception:
            pass
        raise

    return None

