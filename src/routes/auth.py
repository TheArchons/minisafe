from typing import Annotated

from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Request, Form
from argon2 import PasswordHasher
from pydantic import BaseModel, Field
from sqlalchemy import select
from fastapi.responses import RedirectResponse

from src.db.session import Session
from src.db.user import Users

ph = PasswordHasher()

router = APIRouter()


class LoginForm(BaseModel):
    username: str
    password: str


@router.get("/login")
def login_form(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request, name="login.html"
    )


@router.post("/login")
async def login_submit(request: Request, user: Annotated[LoginForm, Form()]):
    with Session() as session:
        saved_user = session.execute(select(Users).where(Users.username == user.username)).scalar_one_or_none()

    if not saved_user:
        # user does not exist
        return request.app.state.templates.TemplateResponse(
            request=request, name="login.html", context={"error": "Invalid Usersname or Password"}
        )
    try:
        ph.verify(saved_user.password_hash, user.password)
    except VerifyMismatchError:
        # invalid password
        return request.app.state.templates.TemplateResponse(
            request=request, name="login.html", context={"error": "Invalid Usersname or Password"}
        )

    request.session["user"] = {
        "id": saved_user.id,
        "role": saved_user.role.value
    }

    return RedirectResponse(url="/", status_code=303)  # TODO Redirect to the previous url


@router.get("/logout")
async def logout(request: Request):
    request.session.clear()

    return RedirectResponse(url="/auth/login", status_code=303)
