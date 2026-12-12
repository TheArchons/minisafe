from fastapi import APIRouter, Request
from sqlalchemy import select

from src.db.files import FileStatus, Files
from src.db.session import Session
from src.utils.s3 import get_file_url
from src.utils.utils import human_readable_bytes

router = APIRouter()


@router.get("/")
async def root(request: Request):
    user = request.session["user"]
    with Session() as session:
        files = session.scalars(
            select(Files)
            .where(
                Files.user_id == user["id"]
            ).where(
                Files.status == FileStatus.uploaded
            ).order_by(Files.uploaded_at.desc())).all()

    for file in files:
        file.url = get_file_url(file.id)
        file.human_readable_file_size = human_readable_bytes(file.file_size)
        file.human_readable_datetime = str(file.uploaded_at).split('.')[0]

    return request.app.state.templates.TemplateResponse(
        request=request, name="index.html", context={"files": files}
    )
