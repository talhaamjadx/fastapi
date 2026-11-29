from fastapi import Depends, status;
from typing import Annotated;
from fastapi.exceptions import HTTPException;
from app.data.fake_db import fake_database;
from app.dependencies import verify_token;
from app.models.user import User;

# we could have used Security, SecurityScopes to implement permission handling as well
# Security replaces 'Depends' in the path operation function, you can pass a scopes array in it which will be the required permissions for the action
# It also exposes SecurityScopes parameter handling as well, meaning the require scopes passed in Security can be access as a param
class CheckPermission():
    def __init__(self, required_permissions: list = []):
        self.required_permissions = required_permissions;
        
    def __call__(self, decoded: Annotated[dict, Depends(verify_token)]):
        if set(decoded['scopes']).isdisjoint(self.required_permissions):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"You do not have enough access rights, missing permissions: {", ".join(self.required_permissions)}")
        return True;
    
    
def get_auth_user(decoded: Annotated[dict, Depends(verify_token)]) -> User:
    user = next((user for user in fake_database if user["username"] == decoded["sub"]), None);
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found");
    return user;