import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator, UUID4


# User model
# This model is used for user registration and responses.
class UserBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    email: EmailStr  # Ensures valid email format
    password: str = Field(..., min_length=8, max_length=100)
    is_active: bool = True  # Indicates if the user is active
    is_superuser: bool = False  # Indicates if the user is a superuser
    is_admin: bool = False  # Indicates if the user is an admin

    @field_validator("password")
    def check_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain at least one number")
        if not any(char in "!@#$%^&*()-_=+[]{}|;:'\",.<>?/`~" for char in value):
            raise ValueError("Password must contain at least one special character")
        return value


class UserCreate(UserBase):
    pass  # Inherits from UserBase


class UserResponse(BaseModel):
    id: UUID4  # Adds ID field
    name : str
    email: EmailStr
    is_active: bool  # Indicates if the user is active
    last_login: datetime # Timestamp of the last login

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


class UserCreatedResponse(BaseModel):
    message: str
    user: UserResponse

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True



# User login model

class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
