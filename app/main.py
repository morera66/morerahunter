"""App FastAPI de MoreraHunter (clon de estudio de WinningHunter)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from .config import BASE_DIR, INGEST_ENABLED, SECRET_KEY
from .db import init_db
from .ingest.scheduler import IngestScheduler
from .routers import api, app_pages, contribute, public, public_api


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler = IngestScheduler() if INGEST_ENABLED else None
    if scheduler:
        scheduler.start()          # ingesta continua en segundo plano
    try:
        yield
    finally:
        if scheduler:
            await scheduler.stop()


app = FastAPI(title="MoreraHunter (estudio)", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")
# Compartir las plantillas con los routers
public.templates = templates
app_pages.templates = templates

app.include_router(public.router)
app.include_router(app_pages.router)
app.include_router(api.router)
app.include_router(contribute.router)
app.include_router(public_api.router)


@app.get("/health")
def health():
    return {"status": "ok"}
