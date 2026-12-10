from sqlalchemy import Table, Column, String, Integer, Enum, ForeignKey;
from app.database.metadata import metadata_obj;

item = Table(
    "items",
    metadata_obj,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(50)),
    Column("size", Enum("S", "M", "L", "XL", "2XL", name="item_size_enum"), default="M"), # name="item_size_enum" is a postgres specific requried field for enum columns
    Column("user_id", ForeignKey("users.id", ondelete="cascade"), nullable=True)
)