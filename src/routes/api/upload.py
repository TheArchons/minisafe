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


class FilePart(BaseModel):
    url: str
    size: int


class UploadInfo(BaseModel):
    file_id: uuid.UUID
    file_parts: list[FilePart]


@router.post("/start")
def start(request: Request, file_info: FileInfo):
    user = request.session["user"]
    num_parts = file_info.size // PART_SIZE
    last_part_size = PART_SIZE
    leftover_size = file_info.size % PART_SIZE

    if leftover_size != 0:
        num_parts += 1
        last_part_size = leftover_size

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

    file_parts = []

    for i in range(num_parts):
        url = s3.generate_presigned_url(
            "upload_part",
            Params={
                "Bucket": settings.s3_bucket,
                "Key": key,
                "UploadId": upload_id,
                "PartNumber": i + 1  # 1 indexed
            },
            ExpiresIn=PRESIGNED_URL_EXPIRATION
        )

        file_parts.append(FilePart(
            url=url,
            size=PART_SIZE if i != num_parts - 1 else last_part_size
        ))

    return UploadInfo(
        file_id=file_id,
        file_parts=file_parts
    )
