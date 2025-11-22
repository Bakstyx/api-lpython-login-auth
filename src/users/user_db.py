from sqlalchemy.orm import Session
from sqlalchemy.future import select
from src.ddbb_template.models import User
from src.schemas.val_users import UserCreate, UserResponse
from datetime import datetime


from src.utils.auth import hash_password, verify_password

def create_user(db: Session, user: UserCreate):
    new_user = User(name=user.name, email=user.email,
                    password=hash_password(user.password),  # Hash the password
                    is_active=user.is_active,
                    is_superuser=user.is_superuser, is_admin=user.is_admin)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)# Fetch latest data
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
    user = db.execute(select(User).where(User.email == user_email, User.is_active)).fetchone()
    if user:
        user.is_active = False
        user.is_deleted_date = datetime.date(datetime.today())
        db.commit()
        return {"message": "User deleted"}
    return None



def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if user and verify_password(password, user.password):
        user.last_login = datetime.date(datetime.today())
        db.commit()
        db.refresh(user)
        return user
    return None


