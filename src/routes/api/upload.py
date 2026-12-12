import uuid
from typing import Annotated

from fastapi import APIRouter, Request, HTTPException, Response
from pydantic import BaseModel, Field

from src.db.files import Files, FileStatus
from src.db.session import Session
from src.s3 import s3
from src.settings import settings
from src.utils.s3 import get_key, get_file_url

router = APIRouter()

PRESIGNED_URL_EXPIRATION = 3600 * 24  # 24 hours
PART_SIZE = 100 * (10 ** 6)


class FileInfo(BaseModel):
    name: str
    type: str
    size: Annotated[int, Field(gt=0)]  # TODO: limit this


class FilePart(BaseModel):
    url: str
    size: int


class UploadInfo(BaseModel):
    file_id: uuid.UUID
    file_parts: list[FilePart]


class UploadResult(BaseModel):
    file_id: uuid.UUID
    etags: list[str]  # should be MD5 valid etags


@router.post("/start")
def start(request: Request, file_info: FileInfo) -> UploadInfo:
    user = request.session["user"]
    num_parts = file_info.size // PART_SIZE
    last_part_size = PART_SIZE
    leftover_size = file_info.size % PART_SIZE

    if leftover_size != 0:
        num_parts += 1
        last_part_size = leftover_size

    with Session.begin() as session:
        file = Files(
            user_id=user["id"],
            file_name=file_info.name,
            file_type=file_info.type,
            file_size=file_info.size,
            num_parts=num_parts
        )
        session.add(file)

        session.flush()

        file_id = file.id

    key = get_key(file_id)

    create_response = s3.create_multipart_upload(
        Bucket=settings.s3_bucket,
        Key=key,
        ContentDisposition=f"inline; filename={file_info.name}",  # TODO: probably unsafe to do this
        ContentType=file_info.type
    )
    upload_id = create_response["UploadId"]

    # save this upload id in the db so we can use this for completing the upload
    with Session.begin() as session:
        file = session.get(Files, file_id)
        file.upload_id = upload_id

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


@router.post("/complete")
def complete(request: Request, upload_result: UploadResult):
    user = request.session["user"]
    with Session() as session:
        file = session.get(Files, upload_result.file_id)

    if file is None or file.user_id != user["id"]:
        raise HTTPException(status_code=404, detail="File not found")

    key = get_key(file.id)

    parts = [
        {
            "PartNumber": idx + 1,
            "ETag": etag
        }
        for idx, etag in enumerate(upload_result.etags)
    ]

    s3.complete_multipart_upload(
        Bucket=settings.s3_bucket,
        Key=key,
        UploadId=file.upload_id,
        MultipartUpload={"Parts": parts}
    )

    with Session.begin() as session:
        file = session.get(Files, upload_result.file_id)
        file.status = FileStatus.uploaded

    return {
        "url": get_file_url(upload_result.file_id)
    }
