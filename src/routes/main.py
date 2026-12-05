from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/")
async def root(request: Request):
    """Root"""
    return request.app.state.templates.TemplateResponse(
        request=request, name="index.html", context={"items": [1, 2, 3]}
    )
