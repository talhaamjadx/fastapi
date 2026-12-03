from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, status, Body, Form;
from pydantic import BaseModel, Field, ConfigDict;
from typing import Annotated;
from fastapi.exceptions import HTTPException;
from app.data.fake_db import fake_database;
from app.dependencies import verify_token;
from app.utils.helpers import CheckPermission, get_auth_user;
from app.models.user import User;
from app.database.user import user;
from sqlalchemy import insert;
from app.database.db_connection import engine;
from pydantic.alias_generators import to_camel;

router = APIRouter(prefix="/users", tags=["users"]);
    
read_permission = CheckPermission(["auth:get_user"]);
    
@router.get("/me", response_model=User, dependencies=[Depends(read_permission)])
def get_me(user: Annotated[User, Depends(get_auth_user)]):
    return user;

# protected route, needs verify_token
@router.get("/protected-route", dependencies=[Depends(verify_token)])
def proected_route():
    return "This is a protected route";

class UserModel(BaseModel):
    first_name: str = Field(max_length=30);
    last_name: str = Field(max_length=30);
    email: str = Field(max_length=30);
    password: str;
    
    model_config = ConfigDict(
        alias_generator=to_camel, # auto converts models field aliases to camel case
        populate_by_name=True, # in the request we can use the model name as well as camel cased aliases
    )

@router.post("/create")
def create_user(user_form: Annotated[UserModel, Form()]) -> JSONResponse:
    with engine.begin() as conn:
        conn.execute(
            insert(user),
            user_form.model_dump()
        )
    return {
        "status": status.HTTP_201_CREATED,
        "message": "User created successfully"    
    };
    