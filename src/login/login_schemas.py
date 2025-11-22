from pydantic import BaseModel, EmailStr
from typing import Optional


# -----------------------------------------------#
#       User login model for API requests
# -----------------------------------------------#


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserLogeddata(BaseModel):
    name: str
    email: EmailStr
    is_active: bool  # Indicates if the user is active

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


class UserLoginResponse(BaseModel):
    message: str
    user: UserLogeddata
    access_token: str
    token_type: str = "bearer"

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True

