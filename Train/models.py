from sqlalchemy import Column, Integer, String, Float
from database import Base


class Dog(Base):
    __tablename__ = "dog"
    id = Column(Integer, primary_key=True, index=True)
    color = Column(String)
    weight = Column(Float)
    name = Column(String)
