from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from src.db.session import Session
from src.db.users import Users, Role
from src.settings import settings
from src.utils.auth import create_user


@asynccontextmanager
async def seed_lifespan():
    if settings.seed_username is not None and settings.seed_password is not None:
        with Session() as session:
            has_rows = session.execute(select(select(Users).exists())).scalar()

            if not has_rows:
                # empty table, create the first user
                create_user(settings.seed_username, settings.seed_password, Role.admin)

    yield


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with seed_lifespan():
        yield
