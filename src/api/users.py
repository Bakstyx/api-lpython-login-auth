
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.utils.initializator import db_proyect

from src.schemas.val_users import UserCreate, UserCreatedResponse, UserLogin
from src.users.user_db import create_user, get_users, get_user_by_email, delete_user, login_user

from src.loggers.loggers import PostgreSQLLogger

logger = PostgreSQLLogger(db_proyect, name="API - users")
router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
def get_list_users():
    return {"message": "List of users"} 


@router.post("/create" ,response_model=UserCreatedResponse)
def create_users(
    user_data: dict, db: Session = Depends(db_proyect._create_session)
):
    """
    Create a new user in the database.
    """
    # Validate the user data
    user_data = UserCreate(**user_data)
    user = create_user(user=user_data, db=db)
    logger.info(f"User {user_data.email} created")
    return {"message": "User created", "user": user}


@router.post("/login", response_model=UserCreatedResponse)
def get_user_login(
    user_data: dict, db: Session = Depends(db_proyect._create_session)
):
    """
    Login a user and return the user data.
    """
    # Validate the user data
    user_data = UserLogin(**user_data)
    
    #validate mail
    user = get_user_by_email(db=db, user_email=user_data.email)
    if user is not None:
        logger.info(f"User {user_data.email} found")
        if user.is_active:
            logger.info(f"User {user_data.email} is active")
            user = login_user(db=db, email=user_data.email, password=user_data.password)
            if user:
                logger.info(f"User {user_data.email} logged in")
                return {"message": "User logged in", "user": user}
            else:
                logger.error(f"Login failed for {user_data.email}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
    else:
        logger.warning(f"User {user_data.email} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )



@router.get("/user/{user_email}")
def get_user(
    user_email: str, db: Session = Depends(db_proyect._create_session)
):
    """
    Get a user by email from the database.
    """
    user = get_user_by_email(db=db, user_email=user_email)
    if user is not None:
        logger.info(f"User {user_email} retrieved")
        return {"message": "User retrieved", "user": user}
    else:
        logger.warning(f"User {user_email} not found")
        return {"message": "User not found"}



@router.get("/list_users", ) #TODO: should only be use by Admins
def get_all_users(
    db: Session = Depends(db_proyect._create_session)
):
    """
    Get all users from the database.
    """
    users = get_users(db=db)
    logger.info(f"Users list retrieved")
    return {"message": "Users list", "users": users}