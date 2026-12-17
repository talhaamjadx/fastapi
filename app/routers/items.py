from operator import or_
from pydantic.alias_generators import to_camel
from enum import Enum
from fastapi import APIRouter, status, Form;
from app.database.db_connection import engine;
from sqlalchemy import text, select, bindparam, func, desc, true, union;
from sqlalchemy.orm import aliased;
from fastapi.responses import JSONResponse;
from pydantic import BaseModel, Field, ConfigDict;
from typing import Annotated;
from app.database.item import item;
from app.database.user import user;
from sqlalchemy import insert, select;
from app.database.orm.models.item import Item as ItemORM;
from app.database.orm.models.user import User as UserORM;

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
    text("INSERT INTO items (id, name) VALUES (:id, :name)"), # 'text' is like executing a raw SQL query. We should avoid using python string literals here, instead insert variables using parameters with ":"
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
        alias_generator=to_camel, # an alias is an alternate name, so basically with to_camel we are saying that convert the fields to camel case and use these as aliases for the model
        populate_by_name=True # for populating model we can use both alias and the actual field name so both snake and camel in this case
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
    
@router.get("/by-name")
def get_item(name: str) -> JSONResponse:
    with engine.connect() as conn:
        # we can use chain where next to each other or write them in a single where and just separate them as multiple arguments
        # for simple equality we can also use "filter_by" instead of where and pass the column name as argument and the value
        stmt = select(item.c.name, item.c.size).where(or_(item.c.name == name, item.c.size == 'L'));
        print(stmt);
        result = conn.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "item": result
    }
    
@router.get("/by-name-orm")
def get_item_orm(name: str) -> JSONResponse:
    # we can use ORM models with engine connections as well but they wont provide as ORM specific features like relationship mappings etc.
    # that only works with ORM Session
    with Session(engine) as session:
        stmt = select(ItemORM).where(ItemORM.name == name);
        # execute function returns a rows of tuples where each tuple in this case will be an item object
        # e.g (Item(name='talha', size='XL', user_id=1),)
        # if we want to then use the returned rows we will have to do something like row[0] to get the actual object
        # scalar or scalars helps us here, it unwraps the tuple for us and always returns the first element of the tuple
        # so we can just simply get the object using 'row'
        # scalar returns the first element (think of using scalars with first), while scalars provides iterator which we can use to get one/first/all
        result = session.scalars(stmt).all();
    return {
        "status": status.HTTP_200_OK,
        "item": result
    }
    
@router.get("/items-label")
def get_items_label() -> JSONResponse:
    with Session(engine) as session:
        # each item can be assigned a label
        stmt = select(text("'some article name'"), ItemORM.name.label("article_name")); # we can execute raw sql in select with 'text', if we wish to use column related methods like 'label' we should use 'literal_column' instead of 'text'
        for row in session.execute(stmt):
            print(f"Article name: {row.article_name}"); # label can be accessed on rows
        items = session.execute(stmt).mappings().all();
    return {
        "success": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/join")
def get_items_join() -> JSONResponse:
    with engine.begin() as conn:
        # sqlalchemy usually infers table from the model placed inside 'select' statement, join_from allows us to explicitly set the tables we want to perform a join on
        # we can also use a simple "join" instead of "join_from" but it only accepts a single table, the other table is infered from the select
        # join and join_from do an inner join
        # the third argument here is the 'ON' clause where we can specify a condition. Normally sqlalchemy infers the ON automatically through foreignkey contraints between the two tables
        # we can use 'outerjoin' function for a left outer join
        # we can use 'full' kwarg for a full join
        # right outer join does not exist in sqlalchemy however we can just fo that by inverting the left and right tables
        stmt = select(item, user).join_from(item, user, item.c.user_id == user.c.id, isouter=True);
        items = conn.execute(stmt).mappings().all();
        # normally SA will infer the from table from the table inside select statement, but in cases like these below we can use "select_from" to set the from table
        # using it with a simple "join" will set the LEFT table explicitly 
        stmt2 = select(func.count("*")).select_from(item);
        count = conn.scalar(stmt2);
    return {
        "success": status.HTTP_200_OK,
        "items": items,
        "count": count
    }
    
@router.get("/by-order")
def items_by_order() -> JSONResponse:
    with Session(engine) as session:
        stmt = select(ItemORM).order_by(ItemORM.id.desc());
        items = session.scalars(stmt).all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-group")
def items_by_group() -> JSONResponse:
    with Session(engine) as session:
        # user table can be aliased and be used by refering to this alternate name
        aliased_user = user.alias();
        # grouping and ordering can also use labels which were given in the select statement
        stmt = select(aliased_user.c.first_name.label("first_name"), func.count(item.c.id).label("total items")).join_from(aliased_user, item).group_by(aliased_user.c.first_name).having(func.count(item.c.id) > 1).order_by(desc("total items"));
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-subquery")
def items_by_subquery() -> JSONResponse:
    with Session(engine) as session:
        # a subquery can be used with the 'subquery' method. A subquery can only be a SELECT in sql and can be used with other select, insert, update, delete statements
        # below we are selecting a count of items with unique user_id, we make it unique by grouping by user_id. After it we just order them by the total count in descending order
        # there is another method called "cte" which in this case would work exactly the same way as a subquery, however the final generated SQL is different
        # CTE produce queries using WITH statement which sits at the top of the main query, while subquery is inline with parenthesis
        # CTE helps with reusability of a statment since it sits at the top, it can be refered to with labels and reused in other statements which sit at the bottom
        # CTE can be DML (insert, update, delete) while subqueries are only SELECT
        # CTE can be chained and ordered
        subq = select(func.count(item.c.id).label("total_items"), item.c.user_id).group_by(item.c.user_id).subquery();
        # in the main statement we are concating the user's name into a fullname and selecting total_items from the subquery. 
        # make note that a join must be performed between the table returned by a subquery and the main left side table (user table) to get related data between the two tables
        stmt = select(func.concat(user.c.first_name, " ", user.c.last_name).label("fullname"), subq.c.total_items).join_from(user, subq, user.c.id == subq.c.user_id).order_by(desc("total_items"));
        print(stmt);
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-cte")
def items_by_cte() -> JSONResponse:
    with Session(engine) as session:
        subq = select(func.count(ItemORM.id).label("total_items"), ItemORM.user_id).group_by(ItemORM.user_id).cte()
        stmt = (
            select(
                func.concat(UserORM.first_name, " ", UserORM.last_name).label("fullname"),
                subq.c.total_items,
            )
            .join_from(UserORM, subq, UserORM.id == subq.c.user_id)
            .order_by(desc(subq.c.total_items))
        )
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }

@router.get("/by-scalar-subquery")
def items_by_scalar_subquery() -> JSONResponse:
    with Session(engine) as session:
        # the code will return username with the number of items a user has
        # it works similar to how the /by-subquery and /by-cte work, the only difference is that we avoid using joins with a scalar subquery
        # subquery returns a table and cannot be used directly inside a select, where clauses, scalar_subquery can be used directly in these clauses
        # scalar_subquery will always return either zero or one row and that row will always contain one column. Think of how aggregate functions work
        # regular subqueries are standalone, meaning they can be executed like regular select statements while scalar_subqueries can be dependent
        # on the outer query that is using the scalar subquery, for this we need to provide context
        # to the scalar_subquery through "correlate" which tells the scalar_subquery about the table being referenced in the scalar_subquery
        # we don't need the scalar_subquery to achieve what we did below, we can do something like this:
        # stmt = stmt = select(func.concat(user.c.first_name, " ", user.c.last_name).label("fullname"), func.count(item.c.id).label("item_count")).where(user.c.id == item.c.user_id).group_by(item.c.user_id);
        subq = select(func.count(item.c.id)).where(user.c.id == item.c.user_id).scalar_subquery().correlate(user);
        stmt = select(func.concat(user.c.first_name, " ", user.c.last_name).label("fullname"), subq.label("item_count"));
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-lateral-subquery")
def items_by_lateral_subquery() -> JSONResponse:
    with Session(engine) as session:
        # lateral subqueries are used when we need to correlate a subquery to the table from the parent query in this case 'user'
        # without lateral we will not be able to reference the user table inside the subquery
        # in simple SQL terms lateral subquery can reference tables from the preceding FROM clause
        subq = select(item.c.id, item.c.name, item.c.user_id).where(item.c.user_id == user.c.id).order_by(item.c.id.desc()).limit(2).lateral();
        stmt = select(func.concat(user.c.first_name, " ", user.c.last_name).label("fullname"), subq.c.id.label("item_id"), subq.c.name).outerjoin(subq, true());
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-without-lateral-subquery")
def items_by_without_lateral_subquery() -> JSONResponse:
    with Session(engine) as session:
        # below is an example of the same query but without the use of lateral, we are essentially trying to grab the top two highest ranked order of each individual user
        # current_item will act as the item from the main query and other_item will act as the item to perform aggregate against
        # we are aggregating counts of an items which have a higher rank than the current item. If rank for an item is less then 2 then it would mean that that item
        # only has 1 or no items ranked higher than itself and this check happens in the ON clause (join_from third argument)
        # we use an left outer join here because we want all the users even if they have no items
        # with lateral this is a straight forward query, we can automatically filter out rows for a particular user from the user of outer query
        current_item = item.alias("current_item");
        other_item = item.alias("other_item");
        higher_items = select(func.count(other_item.c.id)).where(other_item.c.user_id == current_item.c.user_id, current_item.c.id < other_item.c.id).scalar_subquery().correlate(current_item);
        stmt = select(func.concat(user.c.first_name, " ", user.c.last_name).label("fullname"), current_item.c.name, current_item.c.id).join_from(user, current_item, (current_item.c.user_id == user.c.id) & (higher_items < 2), isouter=True);
        items = session.execute(stmt).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/by-union")
def items_by_without_lateral_subquery() -> JSONResponse:
    with Session(engine) as session:
        # union combines the results from both selects and removes duplicates
        # union_all works the same except it retains duplicates
        # intersect returns rows that are matching in both selects, intersect_all retains duplicates
        # except_ only returns rows from the first select which are not present in the second select
        select_1 = select(item.c.id, item.c.name).where(item.c.name.like("polo republica"));
        select_2 = select(item.c.id, item.c.name).where(item.c.name.like("engine"));
        u = union(select_1, select_2);
        items = session.execute(u).mappings().all();
    return {
        "status": status.HTTP_200_OK,
        "items": items
    }
    
@router.get("/test")
def items_by_scalar_subquery() -> JSONResponse:
    with Session(engine) as session:
        pass;
    return {
        "status": status.HTTP_200_OK,
        "items": []
    }