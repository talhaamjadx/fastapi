from fastapi import Depends, status;
from fastapi.security import OAuth2PasswordRequestForm;
from pwdlib import PasswordHash;
from app.data.fake_db import fake_database;
from fastapi.exceptions import HTTPException;
import os;
from datetime import datetime, timedelta, timezone;
import jwt;
from typing import Annotated;

password_hash = PasswordHash.recommended();

ALOGRITHM = "HS256";

def create_access_token(data: dict):
    access_token = jwt.encode(payload=data, key=os.getenv("CLIENT_SECRET"), algorithm=ALOGRITHM);
    return access_token;

def authenticator(body: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = next((user for user in fake_database if user["username"] == body.username), None);
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incorrect username or password");
    if not password_hash.verify(body.password, user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password");
    if not user["active"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="The user is inactive");
    expiry = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("TOKEN_EXPIRY_IN_MINUTES")));
    data = {
        "sub": user["username"],
        "exp": expiry,
        "scopes": user["permissions"]
    }
    return {
        "access_token": create_access_token(data),
        "token_type": "bearer"
    }