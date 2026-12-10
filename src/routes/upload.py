from fastapi import APIRouter, Request

router = APIRouter()

@router.get("/")
def upload(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request, name="upload.html"
    )
