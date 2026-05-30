from starlette import status

from .utils import *
from routers.auth import get_db, authenticate_user, create_access_token, SECURITY_KEY, ALGORITHM, get_current_user
from jose import jwt
from datetime import datetime, timedelta, timezone
import pytest
from fastapi import HTTPException

app.dependency_overrides[get_db] = get_db


def test_authenticate_user(test_user):
    db = TestingSessionLocal()
    authenticate = authenticate_user(test_user.username, "1234", db)

    assert authenticate.username == test_user.username
    assert authenticate.phone_number == test_user.phone_number
    assert authenticate.first_name == test_user.first_name
    assert authenticate.last_name == test_user.last_name
    assert authenticate.email == test_user.email
    assert authenticate.hashed_password == test_user.hashed_password
    assert authenticate.role == test_user.role
    assert authenticate.is_active == test_user.is_active

    wrong_authenticate = authenticate_user(test_user.username, "12890", db)
    assert wrong_authenticate is False

    non_existant_authenticate = authenticate_user("wronguser", "wrong", db)
    assert non_existant_authenticate is False


def test_create_access_token():
    delta = timedelta(minutes=10)
    id = 1
    username = "usernametest"
    role = "roletest"
    token = create_access_token(username, id, role, delta)

    decoded_token = jwt.decode(token, SECURITY_KEY, algorithms=ALGORITHM)

    assert token is not None
    assert decoded_token["sub"] == username
    assert decoded_token["role"] == role
    assert decoded_token["id"] == id

@pytest.mark.asyncio(loop_scope="function")
async def test_get_current_user_valid_user():
    encode = {"sub": "usernametest", "id":1, "role":"roletest"}
    token = jwt.encode(encode, SECURITY_KEY, algorithm=ALGORITHM)

    user = await  get_current_user(token=token)

    assert user is not None
    assert user == {"username": "usernametest", "id": 1, "user_role": "roletest"}


@pytest.mark.asyncio(loop_scope="function")
async def test_get_current_user_invalid_user():
    encode = {"role":"roletest"}
    token = jwt.encode(encode, SECURITY_KEY, algorithm=ALGORITHM)
    with pytest.raises(HTTPException) as exinfo:
        await get_current_user(token=token)
    assert exinfo.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exinfo.value.detail == "Could not validate credentials"

