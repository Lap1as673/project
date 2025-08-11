from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="User Service", version="0.1.0")

# Mock database
users_db: Dict[int, dict] = {
    1: {"id": 1, "name": "John Doe", "email": "john@example.com"},
    2: {"id": 2, "name": "Jane Smith", "email": "jane@example.com"},
}

class UserCreate(BaseModel):
    name: str
    email: str

class User(UserCreate):
    id: int

@app.get("/users/", response_model=dict)
async def list_users():
    return {"users": list(users_db.values())}

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]

@app.post("/users/", response_model=User, status_code=201)
async def create_user(user: UserCreate):
    new_id = max(users_db.keys()) + 1 if users_db else 1
    new_user = {"id": new_id, **user.dict()}
    users_db[new_id] = new_user
    return new_user

@app.get("/health")
async def health_check():
    return {"status": "healthy"}