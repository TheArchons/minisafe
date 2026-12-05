from sqlalchemy.orm import Mapped, mapped_column
from base import Base
from enum import Enum


class Role(Enum):
    admin = "admin"
    user = "user"


class User(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str]
    password_hash: Mapped[str]
    role: Mapped[Role]
