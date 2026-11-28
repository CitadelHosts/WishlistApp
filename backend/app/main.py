import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError

from . import models  # noqa: F401  (register tables)
from .db import Base, engine
from .routes_admin import router as admin_router
from .routes_auth import router as auth_router
from .routes_wishlist import router as wishlist_router

log = logging.getLogger("wishlist")

DB_WAIT_SECONDS = int(os.environ.get("DB_WAIT_SECONDS", "90"))


def init_db() -> None:
    """Create tables, waiting for the database to come up.

    Hosts often start the database and app together, so Postgres may not be
    accepting connections yet when the app boots.
    """
    deadline = time.monotonic() + DB_WAIT_SECONDS
    while True:
        try:
            Base.metadata.create_all(engine)
            return
        except OperationalError:
            if time.monotonic() > deadline:
                raise
            log.warning("Database not ready yet, retrying in 2s…")
            time.sleep(2)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Christmas Wishlist", lifespan=lifespan)

origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
if origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth_router)
app.include_router(wishlist_router)
app.include_router(admin_router)


@app.get("/api/health")
def health():
    return {"ok": True}


# Serve the built Svelte frontend from the same server when it's present
# (the Docker image copies it to STATIC_DIR). Registered last so /api wins.
static_dir = Path(os.environ.get("STATIC_DIR", Path(__file__).parent.parent / "static"))
if (static_dir / "index.html").is_file():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")
