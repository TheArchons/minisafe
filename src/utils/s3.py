import uuid

from sqlalchemy import select

from src.db.files import Files
from src.db.session import Session
from src.db.users import Users


def get_key(file_id: uuid.UUID):
    with Session() as session:
        s3_folder = session.execute(select(Users.s3_folder).join(Files).where(Files.id == file_id)).one_or_none()

    if not s3_folder:
        Exception("File does not exist")

    return "/".join([str(s3_folder), str(file_id)])
