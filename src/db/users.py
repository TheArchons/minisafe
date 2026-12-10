import uuid

from sqlalchemy.orm import Mapped, mapped_column
from .base import Base
from enum import Enum


class Role(Enum):
    admin = "admin"
    user = "user"


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[Role]
    s3_folder: Mapped[uuid.UUID] = mapped_column(default=uuid.uuid4)
