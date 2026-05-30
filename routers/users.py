from http.client import HTTPException
from typing import Annotated

from fastapi import Depends, HTTPException, Path, APIRouter
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session
from starlette import status
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_404_NOT_FOUND

import model
from model import Users
from database import sessionLocal
from .auth import get_current_user, bcrypt_context

router = APIRouter(
    prefix="/user",
    tags=["user"],
)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session,Depends(get_db)]
user_dependency = Annotated[dict,Depends(get_current_user)]


class UserVerification(BaseModel):
    password: str
    new_password: str



@router.get("/", status_code=status.HTTP_200_OK)
async def get__user(user:user_dependency, db:db_dependency):
    if user is None:
        raise HTTPException(status_code=404, detail="authentification failed")
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="Not found")
    return user_model


@router.put("/", status_code=status.HTTP_204_NO_CONTENT)
async def update_password(user: user_dependency, user_verification: UserVerification, db:db_dependency):
    if user is None:
        raise  HTTPException(status_code=401, detail="authentification failed")

    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="user not found")

    if not bcrypt_context.verify(user_verification.password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail="error on password changing")

    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.add(user_model)
    db.commit()



@router.put("/update/{new_number}", status_code=status.HTTP_204_NO_CONTENT)
async  def update_phone_number(new_number: str, user:user_dependency, db:db_dependency):
    if user is None:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED)
    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND)
    user_model.phone_number = new_number
    db.add(user_model)
    db.commit()
