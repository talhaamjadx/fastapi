from fastapi import Depends, status;
from fastapi.security import OAuth2PasswordBearer;
import os;
from fastapi.exceptions import HTTPException;
import jwt;
from jwt.exceptions import DecodeError, ExpiredSignatureError;
from typing import Annotated;

ALOGRITHM = "HS256";

# this below is an example of a parameterized dependency for class. You cannot pass paramters when the using dependency classes
# to overcome this OAuth2PasswordBearer implements a "__call__" function, which is triggers whenever we call the class like a function
# for example when creating oauth2_sceheme object below. Any parameters passed in the path operation or dependency function will be
# passed to the __call__ function and we can perform logic on those params and return values which are returned as the result of
# dependency injection, like below it returns a token 
# 'scopes' parameter is used for OpenAPI documentation only, so when you login through swagger documentation you can set scopes into the token
# for manual API use scopes can be omitted
outh2_scheme = OAuth2PasswordBearer(tokenUrl="api/token", scopes={"auth:get_user": "permission to get auth user"});  
    
def verify_token(token: Annotated[str, Depends(outh2_scheme)]) -> dict:
    try:
        decoded = jwt.decode(token, os.getenv("CLIENT_SECRET"), algorithms=[ALOGRITHM]);
    except DecodeError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token decoding failed")
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token has expired");
    return decoded;
