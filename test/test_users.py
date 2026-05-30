from .utils import *

from routers.users import get_current_user, get_db
from fastapi import  status

app.dependency_overrides[get_current_user] = override_get_current_user
app.dependency_overrides[get_db] = override_get_db


def test_get_user(test_user):
    response = client.get("user/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"username":test_user.username,
                               "email":test_user.email,
                               "role":test_user.role,
                               "is_active":test_user.is_active,
                               "first_name":test_user.first_name,
                               "last_name":test_user.last_name,
                               "id":test_user.id,
                               "hashed_password":test_user.hashed_password,
                               "phone_number":test_user.phone_number}


def test_change_password(test_user):
    response = client.put("user/", json={"password":"1234", "new_password":"1234t"})

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_change_password_wrong_current_password(test_user):
    response = client.put("user/", json={"password":"wrong_password", "new_password":"1234t"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "error on password changing"}



def test_change_phone_number(test_user):
    response = client.put("user/update/1234")

    assert response.status_code == status.HTTP_204_NO_CONTENT






