from fastapi import APIRouter, HTTPException, status

from src.initializator import db_proyect, logger
from src.users.user_crud import (
    create_user,
    delete_user,
    get_user_by_email,
    get_users,
)
from src.users.users_schemas import (
    UserCreate,
    UserCreatedResponse,
    UsersListResponse,
)

router = APIRouter(prefix="/users", tags=["users"])

session = db_proyect.get_sessionmaker()


@router.get("/")
def get_list_users(name: str):
    return {"message": "Route is working", "name": name}


@router.post("/create", response_model=UserCreatedResponse)
def create_users(user_data: UserCreate):
    """
    Create a new user in the database.
    """
    if get_user_by_email(db=session(), user_email=user_data.email):
        logger.warning("User %s already exists", user_data.email)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists",
        )
    user = create_user(user=user_data, db=session())
    logger.info("User %s created", user_data.email)
    return {"message": "User created", "user": user}


@router.get("/user/{user_email}", response_model=UserCreatedResponse)
def get_user(user_email: str):
    """
    Get a user by email from the database.
    """
    user = get_user_by_email(db=session(), user_email=user_email)
    if user is None:
        logger.warning(f"User {user_email} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )  # User
    logger.info(f"User {user_email} retrieved")
    return {"message": "User retrieved", "user": user}

@router.delete("/delete/{user_email}")
def delete_users(user_email: str):
    """
    Delete (deactivate) a user by email from the database
    """
    user = get_user_by_email(db=session(), user_email=user_email)
    if user is None:
        logger.warning(f"User {user_email} not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )  # User
    delete_user_response = delete_user(db=session(), user_email=user_email)
    if delete_user_response is None:
        logger.warning(f"User {user_email} could not be deleted")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User could not be deleted",
        )
    logger.info(f"User {user_email} deleted")
    return delete_user_response


# -----------------------------------------------#
#                Admin Endpoints
# -----------------------------------------------#


# TODO: should only be use by Admins
@router.get(
    "/list_users",
    description="Retrieve all created users into the db",
    response_model=UsersListResponse,
)
def get_all_users():
    """
    Get all users from the database.
    """
    users = get_users(db=session())
    logger.info("Users list retrieved")
    return {"message": "Users list", "users": users}
