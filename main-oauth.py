from fastapi import FastAPI, Depends;
from pydantic import BaseModel;
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm;
from typing import Annotated;
from fastapi.exceptions import HTTPException;

app = FastAPI();

@app.get("/health")
def heath():
    return {
        "status": "Server is healthy!"
    }
    
fake_database: list[dict] = [
    {
        "username": "talha789",
        "email": "talhaamjadx@live.com",
        "age": 27,
        "active": True,
        "hashed_password": "$12345.Iamnumber45"
    },
    {
        "username": "arsalan123",
        "email": "arsalan420@gmail.com",
        "age": 29,
        "active": False,
        "hashed_password": "$12345.jasonbourne123"
    }
]
    
class User(BaseModel):
    username: str;
    email: str;
    age: int;
    active: bool;
    
    
outh2_scheme = OAuth2PasswordBearer(tokenUrl="token");

def create_password_hash(password: str) -> str:
    return "$12345." + password;

@app.post("/token")
def authenticator(body: Annotated[OAuth2PasswordRequestForm, Depends()]):
    hashed_password = create_password_hash(body.password);
    user = next((user for user in fake_database if user["hashed_password"] == hashed_password), None);
    if not user:
        raise HTTPException(status_code=403, detail="Unauthorized");
    if not user["active"]:
        raise HTTPException(status_code=401, detail="The user is inactive");
    return {
        "access_token": user["username"],
        "access_type": "bearer"
    }


def get_current_user(token: Annotated[str, Depends(outh2_scheme)]) -> User:
    user = next((user for user in fake_database if user["username"] == token), None);
    if not user:
        raise HTTPException(status_code=404, detail="User not found");
    return user;
    

@app.get("/users/me", response_model=User)
def getMe(user: Annotated[User, Depends(get_current_user)]):
    return user;