from fastapi import APIRouter, Request

from src.db.session import Session

router = APIRouter()

@router.get("/login")
def login_form(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request, name="login.html"
    )

@router.post("/login")
async def login_submit(request: Request):
    session = Session()

    print(await request.form())