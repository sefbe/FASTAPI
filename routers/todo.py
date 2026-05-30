from typing import Annotated

from _pytest.assertion import truncate
from fastapi import Depends, HTTPException, Path, APIRouter, Request
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session
from starlette import status
from starlette.status import HTTP_401_UNAUTHORIZED
from starlette.templating import Jinja2Templates
from model import Todo, Users
from database import sessionLocal
from .auth import get_current_user
from starlette.responses import RedirectResponse

templates = Jinja2Templates(directory="templates")
router = APIRouter(
    prefix="/todos",
    tags=["todos"],
)



class TodoRequest(BaseModel):
    title : str = Field(min_length=3)
    description : str = Field(min_length=3, max_length=100)
    priority : int = Field(gt=0, lt=6)
    complete : bool


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session,Depends(get_db)]
user_dependency = Annotated[dict,Depends(get_current_user)]

def redirect_to_login():
    redirect_response = RedirectResponse(url="/auth/login-page", status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key="access_token")
    return redirect_response

### Pages ###
@router.get("/todo-page", status_code=status.HTTP_200_OK)
async def render_todo_page(request:Request,db:db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if not user:
            return redirect_to_login()

        todos = db.query(Todo).filter(Todo.owner_id == user.get("id")).all()
        return templates.TemplateResponse(request, name="todos.html", context={"todos": todos, "user": user})
    except Exception as e:
        print(f"Templates error {e}")
        return redirect_to_login()


@router.get("/add-todo-page")
async def render_todo_add(request:Request):

    try:
        user = await get_current_user(request.cookies.get("access_token"))

        if not user:
            return redirect_to_login()
        return templates.TemplateResponse(request, name="add-todo.html", context={"user":user})

    except Exception as e:
        print(f"Templates error {e}")
        return  redirect_to_login()



@router.get("/edit-todo-page/{todo_id}", status_code=status.HTTP_200_OK)
async def render_edit_todo_page(request:Request, todo_id:int, db:db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if not user:
            return redirect_to_login()
        todo = db.query(Todo).filter(Todo.id == todo_id).first()

        return templates.TemplateResponse(request, name="edit-todo.html", context={"user":user, "todo":todo})
    except Exception as e:
        print(f"Templates error {e}")
        return redirect_to_login()



### ENDPOINTS ###
@router.get('/', status_code=status.HTTP_200_OK)
async def read_all(user:user_dependency,  db:db_dependency):
    if user is None:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="authentification failed")
    return db.query(Todo).filter(Todo.owner_id == user.get("id")).all()


@router.get('/todos/{todo_id}', status_code=status.HTTP_200_OK)
async def get_todo(user:user_dependency, db:db_dependency, todo_id:int = Path(gt=0)):
        if user is None:
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="authentification failed")
        model_todo = db.query(Todo).filter(Todo.id == todo_id)\
            .filter(Todo.owner_id == user.get("id")).first()
        if model_todo is not None:
            return model_todo
        raise HTTPException(status_code=404, detail="Not found")


@router.post('/todo', status_code=status.HTTP_201_CREATED)
async  def create_todo(user:user_dependency,  db:db_dependency, todo_request:TodoRequest):
    if user is  None:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="authentification failed")
    todo_model = Todo(**todo_request.model_dump(), owner_id=user.get("id"))
    db.add(todo_model)
    db.commit()


@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async  def update_todo(user : user_dependency,db:db_dependency, todo_request:TodoRequest, todo_id:int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="authentification failed")
    todo_model = db.query(Todo).filter(Todo.id   == todo_id)\
        .filter(Todo.owner_id == user.get("id")).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Not found")

    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete
    db.add(todo_model)
    db.commit()


@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependency, db:db_dependency, todo_id:int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="authentification failed")

    todo_model = db.query(Todo).filter(Todo.id == todo_id)\
        .filter(Todo.owner_id == user.get("id")).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Not found")
    db.query(Todo).filter(Todo.id == todo_id).filter(Todo.owner_id == user.get("id")).delete()
    db.commit()