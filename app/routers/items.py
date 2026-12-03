from pydantic.alias_generators import to_camel, to_snake
from enum import Enum
from fastapi import APIRouter, status, Form;
from app.database.db_connection import engine;
from sqlalchemy import text, select, bindparam;
from fastapi.responses import JSONResponse;
from pydantic import BaseModel, Field, ConfigDict;
from typing import Annotated;
from app.database.item import item;
from app.database.user import user;
from sqlalchemy import insert;

router = APIRouter(prefix="/items");
from sqlalchemy.orm import Session; # we can use session in place of engine.connect like Session(engine)

@router.get("/table/create")
def create_items_table() -> JSONResponse:
    # connect starts a database engine connection but it won't auto commit any changes that we make, for that we must use "commit"
    # in the connection context manager below everything is handled via transactions, if we don't commit then everything will be rolledback
    # as soon as the context manager is exited
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS items (id int, name varchar)"));
        conn.commit();
    return {
            "status": status.HTTP_201_CREATED,
            "messsage": "Items table created successfully"
        }
        
class Item(BaseModel):
    id: int;
    name: str;

@router.post("/table/insert")
def insert_items_table(item: Annotated[Item, Form()]) -> JSONResponse:
    # begin auto commits as soon as the context manager is exited
    with engine.begin() as conn:
        conn.execute(
    text("INSERT INTO items (id, name) VALUES (:id, :name)"), # 'text' is like executing a raw SQL query. We should aboud using pything string literals here, instead insert variables using parametets with ":"
    {"id": item.id, "name": item.name}, # execute accepts a second argument where we can specify which paramters values to insert into the string above. It can be a regular dictionary or a list of dictionaries if we want to insert multiple records
)
    return {
        "status": status.HTTP_200_OK,
            "messsage": "Items inserted successfully"
    };        

@router.get("/table/get")
def get_items() -> JSONResponse:
    with engine.connect() as conn:
        # if we do a select statement with execute, it returns a cursor object. Think of it as a genertor function, to get all the rows at once
        # we can use the 'all' method similar to how it is done in laravel with "Items::all()". We can also do "first", to fetch the first row
        # select execute returns row objects and not python dictionaries, to convert it into dictionaries we use 'mapping'
        # without mapping, fastapi won't know how to serialize the row objects
        rows = [dict(row) for row in conn.execute(text("SELECT id, name FROM items")).mappings().all()];
    return {
        "status": status.HTTP_200_OK,
        "items": rows
    }
    
class Size(str, Enum):
    small = "S";
    medium = "M";
    large = "L";
    extra_large = "XL";
    double_xl = "2XL";
    
class ItemModel(BaseModel):
    name: str = Field(max_length=50);
    size: Size = Size.medium;
    user_id: int;
    
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True
    )
    
@router.post("/create")
def create_item(item_form: Annotated[ItemModel, Form()]) -> JSONResponse:
    with engine.connect() as conn:
        conn.execute(
            insert(item),
            item_form.model_dump()
        )
        conn.commit();
    return {
        "status": status.HTTP_201_CREATED,
        "message": "Item created successfully"    
    };
    
class ItemModel2(BaseModel):
    name: str = Field(max_length=50);
    size: Size = Size.medium;
    first_name: str;
    
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True
    )
    
# we can use scalar_subquery to populate a column after running it though a subquery
sub_query = select(user.c.id).where(user.c.first_name == bindparam("first_name")).scalar_subquery();

class UserResource(BaseModel):
    id: int;
    first_name: str;
    last_name: str;
    email: str;
    
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )
   
class ItemResource(BaseModel):
    id: int;
    name: str;
    size: str;
    user: UserResource;
    
@router.post("/create/by-user")
def create_item(item_form: Annotated[ItemModel2, Form()]) -> JSONResponse:
    with engine.begin() as conn:
        result = conn.execute(
            insert(item).values(user_id=sub_query).returning(
                item    
            ),
            item_form.model_dump()
        )
        created_item = result.mappings().one();
        created_item_user = conn.execute(select(user).where(user.c.id == created_item['user_id'])).mappings().one();
    return {
        "status": status.HTTP_201_CREATED,
        "message": "Item created successfully",
        "item": ItemResource.model_validate({**created_item, "user": created_item_user})    
    };