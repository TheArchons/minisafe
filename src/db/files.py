import datetime
import uuid
from enum import Enum

from sqlalchemy import func, ForeignKey, Column, DateTime, CheckConstraint, BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class FileStatus(Enum):
    uploading = "uploading"
    uploaded = "uploaded"


class Files(Base):
    __tablename__ = "files"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.uuidv7())
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    file_name: Mapped[str]
    file_size: Mapped[int] = mapped_column(BigInteger, CheckConstraint("file_size > 0"))
    file_type: Mapped[str]
    num_parts: Mapped[int] = mapped_column(CheckConstraint("num_parts > 0"))
    uploaded_at = Column(DateTime, default=datetime.datetime.now)
    status: Mapped[FileStatus] = mapped_column(default=FileStatus.uploading)
    upload_id: Mapped[str | None]
