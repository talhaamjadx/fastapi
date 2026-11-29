from fastapi import FastAPI, Query, Path, Body, Header, Response, status, Form, UploadFile, Request, Depends;
from pydantic import BaseModel, Field, HttpUrl;
from db_connection import engine;
from enum import Enum;
from typing import Annotated, Literal, Any;
from fastapi.responses import JSONResponse, RedirectResponse;
from fastapi.encoders import jsonable_encoder; #used to convert python specific fields to JSON compatible fields
from fastapi.exceptions import HTTPException;


def verify_token(access_token: Annotated[str | None, Header()] = None):
    pass;
    # if not access_token:
    #     raise HTTPException(status_code=403, detail="Access token is not provided");

# global dependencies, resolved on each route
app = FastAPI(dependencies=[Depends(verify_token)]);

class Image(BaseModel):
    url: HttpUrl;
    title: str = Field(max_length=25);
    
    model_config={
        "json_schema_extra": {
            "examples": [
                {
                    "url": "an https image url",
                    "title": "an image title"
                },
            ]
        }
    }

class Item(BaseModel):
    name: str;
    quantity: int = Field(0, lt=10);
    description: str | None = None;
    tags: set[str] = set();  # the tags will become unique even if there are duplicates passed in the request body
    image: Image | None = None;
    
class ItemResource(BaseModel): # item response model
    name: str;
    description: str;
    
@app.get("/")
def index():
    return {
        "text": "hello world"
    };
    
class ItemException(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code=status_code;
        self.status_code=status_code;
        self.message=message;
    
@app.exception_handler(ItemException)
def handle_item_exception(request: Request, exp: ItemException):
    return JSONResponse(content={
        "status": exp.status_code,
        "message": exp.message
    }, status_code=exp.status_code)
    
@app.get("/item/{item_id}")
def getItem(item_id: Annotated[int, Path(gt=0)]):
    if item_id > 5:
        raise ItemException(status_code=500, message="invalid item id provided");
    return {
        "id": item_id
    } 
    
class Pagination(BaseModel):
    page: int =  Field(1, gt=0);
    perPage: int = Field(1, gt=0);
    
class Sorting(BaseModel):
    sortBy: Literal["name", "quantity"] = "name";
    sortOrder: Literal["asc", "desc"] = "asc";
    
class Search(BaseModel):
    search: str | None = None;

def search_extracted(search: Annotated[Search, Query()]) -> str:
    return search;

# dependenable can be a Class too, because dependency injection can be done through anything that is callable e.g. functions and classes (object of a class is called like a function)
class CommonQueryParams:
    def __init__(self, pagination: Annotated[Pagination, Query()], sorting: Annotated[Sorting, Query()], search: Annotated[search_extracted, Depends()]):
        self.pagination = pagination;
        self.sorting = sorting;
        self.search = search;
        
def logger():
    print("logging...");
    
# for dependencies where we don't return anything but still want some code to run before the path function is called, we can just add then to the path operation decorator
@app.get("/items", dependencies=[Depends(logger)])
def getItems(common_params: Annotated[CommonQueryParams, Depends()], user_agent: Annotated[str, Header()]):
    return {
        "pagination": common_params.pagination,
        "sorting": common_params.sorting,
        "search": common_params.search,
        "user-agent": user_agent
    }

@app.post("/item", response_model=Item, response_model_include={"name", "description"})
def saveItem(item: Annotated[Item, Body(embed=True)]):
    return item;

# dependable in this case is the 'direct_response' function, the function can take all the path parameters that a normal path function defined underneath a path decorator can take
# the use of dependency injection in this case is code reuse
def direct_response(redirect: Annotated[bool, Query()] = False):
    if redirect:
        return RedirectResponse(url="https://www.youtube.com");
    else:
        return JSONResponse(content={
            "success": True,
            "status_code": 200,
            "message": "This request was sucessfull"
        })

@app.get("/direct-response", response_model=None)
def directResponse(redirect: Annotated[direct_response, Depends()]) -> RedirectResponse | JSONResponse:
    return redirect;
        
class UserBase(BaseModel):
    name: str;
    email: str;
    
class UserRequest(UserBase):
    password: str;
    
class UserResource(UserBase):
    hashed_password: str;
    
def create_password_hash(password: str):
    hashed = "$12344.1334." + password;
    return hashed;

@app.post("/user", response_model=UserResource) # response_model does not have to be a pydantic model, it can be simple datatypes as well like lists, dicts etc.
def createUser(user: Annotated[UserRequest, Form()], profile_picture: UploadFile): # we can also use File witk annoated and type as 'bytes' but it is recommened to use UploadFile for large files
    file_contents = profile_picture.file.read();
    return UserResource(**user.model_dump(), hashed_password=create_password_hash(user.password));

@app.post("/user/create")
def createUser(user: Annotated[UserRequest, Body()]) -> JSONResponse:
    created_user = UserResource(**user.model_dump(), hashed_password=create_password_hash(user.password));
    return JSONResponse(content=created_user.model_dump(), status_code=status.HTTP_201_CREATED);