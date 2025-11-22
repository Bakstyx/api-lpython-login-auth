from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.utils.initializator import db_proyect

from src.schemas.val_users import UserCreate, UserCreatedResponse, UserLogin
from users.user_crud import (
    create_user,
    get_users,
    get_user_by_email,
    delete_user,
    login_user,
)

from src.loggers.loggers import PostgreSQLLogger

logger = PostgreSQLLogger(db_proyect, name="API - users")
router = APIRouter(prefix="/users", tags=["users"])
