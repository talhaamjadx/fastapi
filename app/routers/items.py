from fastapi import APIRouter, status, Form;
from app.database.db_connection import engine;
from sqlalchemy import text;
from fastapi.responses import JSONResponse;
from pydantic import BaseModel;
from typing import Annotated;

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