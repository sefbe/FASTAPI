from fastapi import FastAPI, Request, status

import model

from database import  engine
from routers import  auth, todo, admin, users
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
app = FastAPI()

model.Base.metadata.create_all(engine)


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def test( request: Request):
    return RedirectResponse("/todos/todo-page", status_code=status.HTTP_302_FOUND)

@app.get("/healthy")
async def healthy_check():
    return {"status": "healthy"}

app.include_router(auth.router)
app.include_router(todo.router)
app.include_router(admin.router)

app.include_router(users.router)

