from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from src.routes import root

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

app.mount("/src/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.state.templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(root.router)
