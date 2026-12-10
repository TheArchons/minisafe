import uuid
from typing import Annotated

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field
from sqlalchemy import insert, select

from src.db.files import Files
from src.db.session import Session
from src.db.users import Users
from src.s3 import s3
from src.settings import settings

router = APIRouter()

PRESIGNED_URL_EXPIRATION = 3600 * 24  # 24 hours
PART_SIZE = 100 * (10 ** 6)


class FileInfo(BaseModel):
    name: str
    size: Annotated[int, Field(gt=0)]  # TODO: limit this


class UploadInfo(BaseModel):
    file_id: uuid.UUID
    upload_part_urls: list[str]


@router.post("/start")
def start(request: Request, file_info: FileInfo):
    user = request.session["user"]
    num_parts = file_info.size // PART_SIZE

    if file_info.size % PART_SIZE != 0:
        num_parts += 1

    with Session.begin() as session:
        file_id = session.execute(insert(Files).values(
            user_id=user["id"],
            file_name=file_info.name,
            file_size=file_info.size,
            num_parts=num_parts
        ).returning(Files.id)).one()[0]

    with Session() as session:
        s3_folder = session.execute(select(Users.s3_folder).select_from(Users).where(Users.id == user["id"])).one()[0]

    key = "/".join([str(s3_folder), str(file_id)])

    create_response = s3.create_multipart_upload(Bucket=settings.s3_bucket, Key=key)
    upload_id = create_response["UploadId"]

    upload_part_urls = []

    for i in range(num_parts):
        upload_part_urls.append(s3.generate_presigned_url(
            "upload_part",
            Params={
                "Bucket": settings.s3_bucket,
                "Key": key,
                "UploadId": upload_id,
                "PartNumber": i + 1  # 1 indexed
            },
            ExpiresIn=PRESIGNED_URL_EXPIRATION
        ))

    return UploadInfo(
        file_id=file_id,
        upload_part_urls=upload_part_urls
    )
