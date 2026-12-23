from pydantic import BaseModel, ConfigDict, Field
from models import RoleType

class UserBase(BaseModel):
    login: str = Field(min_length=8,max_length=50)

class UserLogin(BaseModel):
    login: str
    password: str 

class Token(BaseModel):
    access_token: str 
    token_type: str = "bearer"


class UserCreate(UserBase):
    password: str = Field(min_length=8,max_length=50)
    role: RoleType = RoleType.USER

class UserResponse(BaseModel):
    login: str
    id: int
    role: RoleType

    model_config = ConfigDict(from_attributes=True)

