from urllib import response

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from database import Base
from fastapi.testclient import TestClient
import  pytest
from model import Todo, Users
from main import app
from routers.users import bcrypt_context

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:test1234%3F@localhost/TestDB"

engine = create_engine(SQLALCHEMY_DATABASE_URL)


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return {"username":"codingwithseftest", "id":1, "user_role":"admin"}


client = TestClient(app)

@pytest.fixture
def test_user():

    user = Users(
        username="codingwithseftest",
        email="codingwithseftest@gmail.com",
        first_name="seftest",
        last_name="guitte",
        role="admin",
        is_active=True,
        hashed_password=bcrypt_context.hash("1234"),
        phone_number="+1 1234 5678"
    )
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user

    with engine.connect() as conn:
        conn.execute(text("DELETE FROM users;"))
        conn.execute(text("ALTER SEQUENCE users_id_seq RESTART WITH 1;"))
        conn.commit()

@pytest.fixture
def test_todo():

    todo = Todo(
        title="Learn to code",
        description="need to learn everday",
        priority=5,
        complete=False,
        owner_id=1
    )
    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    db.refresh(todo)
    db.close()
    yield todo

    with engine.connect() as conn:
        conn.execute(text("DELETE FROM todos;"))
        conn.execute(text("ALTER SEQUENCE todos_id_seq RESTART WITH 1;"))
        conn.commit()


