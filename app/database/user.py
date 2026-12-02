from sqlalchemy import Table, Column, Integer, String, TypedColumns, Named;
from app.database.metadata import metadata_obj;

# user = Table(
#     "users",
#     metadata_obj,
#     Column("id", Integer, primary_key=True, autoincrement=True),
#     Column("first_name", String(30)),
#     Column("last_name", String(30)),
#     Column("email", String(30)),
#     Column("password", String)
# )

# above the plain way of creating models in sqlalchemy
# the way below is equivalent but provides better editor/IDE support for autocomplete etc.
class user_columns(TypedColumns):
    id: Named[int] = Column(primary_key=True, autoincrement=True);
    first_name: Named[str] = Column(String(30));
    last_name: Named[str] = Column(String(30));
    email: Named[str] = Column(String(30));
    password: Named[str] = Column(String(30));

user = Table("users", metadata_obj, user_columns);