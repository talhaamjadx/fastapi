from fastapi import APIRouter, Depends, status;
from pydantic import BaseModel;
from typing import Annotated;
from fastapi.exceptions import HTTPException;
from app.data.fake_db import fake_database;
from app.dependencies import verify_token;
from app.utils.helpers import CheckPermission, get_auth_user;
from app.models.user import User;

router = APIRouter(prefix="/users", tags=["users"]);
    
read_permission = CheckPermission(["auth:get_user"]);
    
@router.get("/me", response_model=User, dependencies=[Depends(read_permission)])
def get_me(user: Annotated[User, Depends(get_auth_user)]):
    return user;

# protected route, needs verify_token
@router.get("/protected-route", dependencies=[Depends(verify_token)])
def proected_route():
    return "This is a protected route";