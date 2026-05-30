from fastapi import FastAPI, Depends, HTTPException, Path
from pydantic import BaseModel, Field
import models
from typing import Annotated
from database import engine, sessionLocal
from sqlalchemy.orm import Session
from models import Dog
from starlette import status

app = FastAPI()

models.Base.metadata.create_all(engine)


class DogRequest(BaseModel):
    color : str = Field(min_length=3)
    weight : float = Field(gt=0)
    name : str = Field(min_lenght=3)
    
    
    model_config={
        "json_schema_extra":
        {
        "example":
        {
            "color": "The Dog color",
            "weight": "How much weight the dog",
            "name": "Domestic name"
        }
        
        }
        }
def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        
db_dependency = Annotated[Session, Depends(get_db)]


@app.get("/", status_code=status.HTTP_200_OK)
async def read_all(db:db_dependency):
    return db.query(Dog).all()
    

@app.get("/dogs/{dog_id}", status_code=status.HTTP_200_OK)
async def read_dog(db: db_dependency, dog_id: int = Path(gt=0)):
    dog_model =  db.query(Dog).filter(Dog.id == dog_id).first()
    if dog_model is not None:
        return dog_model
    
    raise HTTPException(status_code=404, detail="Dog not found")
    
@app.post("/dog/create", status_code=status.HTTP_201_CREATED)
async def create_dog(db : db_dependency, dog_request: DogRequest):
    new_dog = Dog(**dog_request.model_dump())
    db.add(new_dog)
    db.commit()
    
@app.put("/dogs/{dog_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_dog(db : db_dependency, dog_request: DogRequest, dog_id:int = Path(gt=0)):
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if dog is  None:
        raise HTTPException(status_code=404, detail="Dog not found")
    dog.color = dog_request.color
    dog.weight = dog_request.weight
    dog.name = dog_request.name
    db.commit()
    db.refresh(dog)
    
    
@app.delete("/dog/{dog_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dog(db : db_dependency, dog_id : int = Path(gt=0)):
    dog = db.query(Dog).filter(Dog.id == dog_id).first()
    if not dog:
        raise HTTPException(status_code=404, detail="dog not found")
    db.query(Dog).filter(Dog.id == dog_id).delete()
    db.commit()
    
    
    
