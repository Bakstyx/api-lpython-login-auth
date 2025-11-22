from datetime import datetime

from sqlalchemy.future import select
from sqlalchemy.orm import Session

from src.users.users_schemas import User, UserCreate
from src.utils.auth import hash_password


def create_user(db: Session, user: UserCreate):
    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),  # Hash the password
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        is_admin=user.is_admin,
        role=user.role,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Fetch latest data
    return new_user.__dict__  # Return the user response


def get_users(db: Session):
    result = db.execute(select(User))
    return result.scalars().all()


def get_user_by_email(db: Session, user_email: str):
    result = db.query(User).where(User.email == user_email).first()
    if result:
        return result
    return None


def delete_user(db: Session, user_email: str):
    user = (
        db.query(User)
        .filter(
            User.email == user_email,
            User.is_active)
        .first()
    )
    if user is None:
        return {"message": "User not found"}
    user.is_active = False
    user.is_deleted_date = datetime.today().date()
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User deleted"}
