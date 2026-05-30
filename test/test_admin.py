from starlette import status

from .utils import *
from routers.admin import get_db, get_current_user


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_admin_read_all_authenticated(test_user, test_todo):
    response = client.get("admin/todos")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"title":test_todo.title,
                                "id":test_todo.id,
                                "description":test_todo.description,
                                "owner_id":test_todo.owner_id,
                                "complete":test_todo.complete,
                                "priority":test_todo.priority,}]

def test_admin_delete_todo(test_user, test_todo):
    response = client.delete("/admin/todos/1")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()

    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model is None
    db.close()


def test_admin_delete_not_found(test_user, test_todo):
    response = client.delete("/admin/todos/4")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}