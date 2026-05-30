
from starlette import status

from routers.todo import  get_db, get_current_user
from .utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user



def test_read_all_authenticated(test_user, test_todo):
    response = client.get("/todos")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"title":"Learn to code",
                                "description":"need to learn everday",
                                "priority":5,
                                "complete":False,
                                "owner_id":1,
                                "id":1}]


def test_read_one_authenticated(test_user, test_todo):
    response = client.get("/todos/todos/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"title":"Learn to code",
                                "description":"need to learn everday",
                                "priority":5,
                                "complete":False,
                                "owner_id":1,
                                "id":1}



def test_read_one_authenticated_not_found(test_user, test_todo):
    response = client.get("/todos/todos/199")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


def test_create_todo(test_user, test_todo):
    requestTodo = {
        "title": "New title",
        "description": "New description",
        "priority": 5,
        "complete": False,
    }
    response = client.post("/todos/todos", json=requestTodo)
    assert response.status_code == status.HTTP_201_CREATED


    db = TestingSessionLocal()
    model_todo = db.query(Todo).filter(Todo.id == 2 ).first()

    assert model_todo.title == requestTodo.get("title")
    assert model_todo.description == requestTodo.get("description")
    assert model_todo.priority == requestTodo.get("priority")
    assert model_todo.complete == requestTodo.get("complete")

    db.close()


def test_update_todo(test_user, test_todo):

    request_data = {
        "title":"change the title of the already saved todo",
        "description":"Change description",
        "priority": 5,
        "complete": True,
    }

    response = client.put(f"/todos/todo/{test_todo.id}", json=request_data)

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == test_todo.id).first()

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert model.title == request_data.get("title")
    assert model.description == request_data.get("description")
    assert model.priority == request_data.get("priority")

    db.close()


def test_update_todo_not_found(test_user, test_todo):

    request_data = {
        "title":"change the title of the already saved todo",
        "description":"Change description",
        "priority": 5,
        "complete": True,
    }

    response = client.put(f"/todos/todo/388", json=request_data)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Not found"}



def test_delete_todo(test_user, test_todo):

    response = client.delete("/todos/todos/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()

    assert model is None

    db.close()


def test_delete_todo_not_found(test_user, test_todo):

    response = client.delete("/todos/todos/34")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Not found"}

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()

    assert model is not None
    db.close()


