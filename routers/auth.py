from datetime import timedelta, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import  BaseModel, Field
from starlette import status
from jose import jwt, JWTError
from starlette.status import HTTP_401_UNAUTHORIZED
from fastapi.templating import Jinja2Templates
from model import Users
from passlib.context import CryptContext
from database import sessionLocal
from sqlalchemy.orm import Session
from typing import Annotated

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

SECURITY_KEY = "5ee033361370aa4366ffe84656b9a5117a0d2e1c3b5ffcca1d4de3fa23f7d6df"
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

class UserRequest(BaseModel):
    email : str
    username: str
    first_name: str
    last_name: str
    password: str
    role: str
    phone_number: str

class Token(BaseModel):
    access_token : str
    token_type: str

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session,Depends(get_db)]

templates = Jinja2Templates(directory="templates")

### Pages ###
@router.get("/login-page")
def render_login_page(request:Request):
    return templates.TemplateResponse(request, "login.html", context={})

@router.get("/register-page")
def render_register_page(request:Request):
    return templates.TemplateResponse(request, "register.html", context={})

### ENDPOINTS ###
def authenticate_user(user_name, password, db:db_dependency ):
    user = db.query(Users).filter(Users.username == user_name).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user

def create_access_token(username:str, user_id :int, role: str, expire_date :timedelta):
    encode = {"sub": username, "id":user_id, "role":role}
    expires = datetime.now(timezone.utc) + expire_date
    encode.update({"exp":expires})
    return jwt.encode(encode, SECURITY_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str , Depends(oauth2_bearer)]):
    try:
        playload = jwt.decode(token, SECURITY_KEY, algorithms=[ALGORITHM])
        username: str = playload.get("sub")
        user_role : str = playload.get("role")
        id: int = playload.get("id")
        if username is None or id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
        return  {"username":username, "id":id, "user_role":user_role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")





@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(user_request: UserRequest, db:db_dependency):
    create_user_model = Users(
        email=user_request.email,
        username=user_request.username,
        first_name=user_request.first_name,
        last_name=user_request.last_name,
        hashed_password=bcrypt_context.hash(user_request.password),
        role=user_request.role,
        is_active=True,
        phone_number= user_request.phone_number
    )
    db.add(create_user_model)
    db.commit()
    db.refresh(create_user_model)



    return create_user_model


@router.post("/token", response_model=Token, status_code=status.HTTP_201_CREATED)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db:db_dependency):

    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    return {"access_token":token, "token_type":"bearer"}
