from enum import Enum
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from BD import get_db
from auth import create_access_token, get_current_user
import CRUD_users
from diagrams.pydan_user import UserCreate, UserResponse, Token
from models import User

router = APIRouter(tags=["Auth & Users"])

@router.post("/register", response_model=UserResponse)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        return CRUD_users.create_user(
            db=db,
            login=user_data.login,
            password=user_data.password,
            role=user_data.role
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    user = CRUD_users.get_user_login(db, form_data.username)
    if not user or user.password != form_data.password:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    
    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role.value}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/users/me", response_model=UserResponse)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
