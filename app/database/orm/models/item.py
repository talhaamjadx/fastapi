from app.database.orm.base import Base;
from sqlalchemy import String, Enum, ForeignKey;
from sqlalchemy.orm import Mapped, mapped_column, relationship;
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.database.orm.models.user import User

class Item(Base):
    __tablename__ = "items";

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True);
    name: Mapped[str] = mapped_column(String(50));
    size: Mapped[str] = mapped_column(Enum("S", "M", "L", "XL", "2XL", name="item_size_enum"), default="M");
    user_id = mapped_column(ForeignKey("users.id", ondelete="cascade"));
    user: Mapped["User"] = relationship(back_populates="items");

