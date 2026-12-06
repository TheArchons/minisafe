from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.templating import Jinja2Templates

from src.lifespan import lifespan
from src.routes import root, auth
from src.settings import settings

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.state.templates = Jinja2Templates(directory=BASE_DIR / "templates")

# Middleware
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)

# Routers

app.include_router(root.router)
app.include_router(auth.router, prefix="/auth")
