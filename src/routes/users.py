from typing import Annotated

from argon2 import PasswordHasher
from fastapi import APIRouter, Request, Form, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from starlette.responses import RedirectResponse

from src.db.session import Session
from src.db.users import Users, Role

router = APIRouter()
ph = PasswordHasher()


class UserForm(BaseModel):
    username: str
    password: str | None = None
    role: Role


@router.get('/')
def get_users(request: Request):
    with Session() as session:
        users = session.scalars(select(Users)).all()

    return request.app.state.templates.TemplateResponse(
        request=request, name="users.html", context={
            "users": users
        }
    )


@router.get('/{user_id}')
def get_user(request: Request, user_id: int):
    with Session() as session:
        # we call this profile because otherwise it would conflict with the current user's session object
        profile = session.get(Users, user_id)

    if not profile:
        raise HTTPException(status=404, detail="User not found")

    return request.app.state.templates.TemplateResponse(
        request=request, name="user_detail.html", context={
            "profile": profile, "roles": Role
        }
    )


# should probably be a patch method instead but forms only support GET/POST
@router.post('/{user_id}')
def update_user(request: Request, user_id: int, user: Annotated[UserForm, Form()]):
    with Session.begin() as session:
        profile = session.get(Users, user_id)

        if not profile:
            raise HTTPException(status=404, detail="User not found")

        profile.username = user.username
        profile.role = user.role

        if user.password is not None:
            profile.password_hash = ph.hash(user.password)

    return RedirectResponse("/users", status_code=303)
