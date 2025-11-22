from src.database import Base
from sqlalchemy import Column, String, Boolean, Date, func
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator, UUID4
from typing import List


#-----------------------------------------------#
#           User model database table
#-----------------------------------------------#


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "log_auth"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    role = Column(String, default="user")  # RBAC role: user, admin, service
    created_date = Column(Date, server_default=func.now())
    updated_date = Column(Date, server_default=func.now(), onupdate=func.now())
    last_login = Column(Date, server_default=func.now())
    is_deleted_date = Column(Date, server_default=None)



# -----------------------------------------------#
#       User model api requests/responses
# -----------------------------------------------#
# User model
# This model is used for user registration and responses.
class UserBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    email: EmailStr  # Ensures valid email format
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password must be at least 8 characters long, contain at least one number and one special character."
    )
    is_active: bool = Field(default=True)  # Indicates if the user is active
    is_superuser: bool = Field(default=False)  # Indicates if the user is a superuser
    is_admin: bool = Field(default=False)  # Indicates if the user is an admin
    role: str = Field(
        default="user",
        description="RBAC role: user, admin, service",
        examples=["user", "admin", "service"],
        validate_default=True,
    )# RBAC role: user, admin, service
    @field_validator("password")
    def check_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one number")
        if not any(char in "!@#$%^&*()-_=+[]{}|;:'\",.<>?/`~" for char in value):
            raise ValueError("Password must contain at least one special character")
        return value
    # Validator to enforce valid roles
    @field_validator("role")
    def validate_role(cls, value):
        VALID_ROLES = {"user", "admin", "service"}
        if value not in VALID_ROLES:
            raise ValueError(f"Role must be one of {VALID_ROLES}")
        return value


class UserCreate(UserBase):
    pass  # Inherits from UserBase


class UserResponse(BaseModel):
    id: UUID4  # Adds ID field
    name: str
    email: EmailStr
    is_active: bool  # Indicates if the user is active
    last_login: datetime  # Timestamp of the last login

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


class UserCreatedResponse(BaseModel):
    message: str
    user: UserResponse

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


class UsersListResponse(BaseModel):
    message: str
    users: List[UserResponse]

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True




