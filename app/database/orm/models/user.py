from app.database.orm.base import Base;
from sqlalchemy import String;
from sqlalchemy.orm import Mapped, mapped_column, relationship;
from typing import List;
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.database.orm.models.item import Item;

class User(Base):
    __tablename__ = "users";

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True);
    first_name: Mapped[str] = mapped_column(String(30));
    last_name: Mapped[str] = mapped_column(String(30));
    email: Mapped[str] = mapped_column(String(30));
    password: Mapped[str];
    items: Mapped[List["Item"]] = relationship(back_populates="user");

