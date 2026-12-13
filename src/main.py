from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from src.db.session import Session
from src.db.users import Users
from src.lifespan import lifespan
from src.routes import root, auth, upload, users, api
from src.settings import settings

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Jinja


def current_user(request: Request):
    """For Jinja2 context_processors, so the dashboard has user information"""
    return {'user': request.state.user}


app.state.templates = Jinja2Templates(
    directory=BASE_DIR / "templates",
    context_processors=[current_user]
)


# Middleware
@app.middleware("http")
async def require_session_middleware(request: Request, call_next):
    logged_in = "user" in request.session
    if request.url.path == "/auth/login":
        if logged_in:
            return RedirectResponse("/", 303)  # they're logged in so they shouldn't be on the login page
    elif not logged_in and not (request.url.path == 'static' or request.url.path.startswith('/static/')):
        # not logged in
        return RedirectResponse("/auth/login", status_code=303)

    return await call_next(request)


@app.middleware("http")
async def get_user_information_middleware(request: Request, call_next):
    logged_in = "user" in request.session

    if logged_in:
        # get user information
        with Session() as session:
            request.state.user = session.get(Users, request.session["user"]["id"])

    return await call_next(request)

app.add_middleware(SessionMiddleware, secret_key=settings.secret_key, https_only=True)

# Routers

app.include_router(root.router)
app.include_router(auth.router, prefix="/auth")
app.include_router(upload.router, prefix="/upload")
app.include_router(users.router, prefix="/users")
app.include_router(api.router, prefix="/api")
