import uuid

from sqlalchemy import select

from src.db.files import Files
from src.db.session import Session
from src.db.users import Users
from src.settings import settings

S3_BASE_URL = f"https://{settings.s3_bucket}.s3.{settings.s3_region_name}.amazonaws.com/"


def get_key(file_id: uuid.UUID):
    with Session() as session:
        s3_folder = session.scalar(select(Users.s3_folder).join(Files).where(Files.id == file_id))

    if s3_folder is None:
        raise FileNotFoundError("File does not exist")

    return "/".join([str(s3_folder), str(file_id)])


def get_file_url(file_id: uuid.UUID):
    return S3_BASE_URL + str(get_key(file_id))
