from sqlalchemy import  create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL")
# SQLALCHEMY_DATABASE_URL = "postgresql://postgres:test1234%3F@localhost/TodoApplicationDatabase"
# SQLALCHEMY_DATABASE_URL = "mysql + pymysql://root:test1234@localhost:3306/TodoApplicationDatabase"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()