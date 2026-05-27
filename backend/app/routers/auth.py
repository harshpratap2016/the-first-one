from datetime import datetime, timedelta
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.core.database import get_database
from backend.app.core.security import create_access_token, get_current_user, get_password_hash, verify_password
from backend.app.models.user import UserCreate, UserOut

router = APIRouter()


@router.post("/register", response_model=UserOut)
async def register_user(user_in: UserCreate):
    db = get_database()
    existing = await db["users"].find_one({"email": user_in.email})
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user_id = str(uuid4())
    created_at = datetime.utcnow()
    user = {
        "_id": user_id,
        "email": user_in.email,
        "full_name": user_in.full_name,
        "hashed_password": get_password_hash(user_in.password),
        "created_at": created_at,
    }
    await db["users"].insert_one(user)
    return UserOut(id=user_id, email=user_in.email, full_name=user_in.full_name, created_at=created_at)


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    db = get_database()
    user = await db["users"].find_one({"email": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    access_token_expires = timedelta(minutes=30)
    token = create_access_token({"sub": user["_id"]}, expires_delta=access_token_expires)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me")
async def read_current_user(current_user: Annotated[dict[str, Any], Depends(get_current_user)]):
    return {"id": current_user["_id"], "email": current_user["email"], "full_name": current_user.get("full_name")}
