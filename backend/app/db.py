import os

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


def database_url() -> str | URL:
    """DATABASE_URL if set, otherwise built from DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME.

    The separate variables let a host fill in the password on its own (and any
    special characters in it are escaped correctly).
    """
    if url := os.environ.get("DATABASE_URL"):
        return url
    return URL.create(
        "postgresql+psycopg",
        username=os.environ.get("DB_USER", "wishlist"),
        password=os.environ.get("DB_PASSWORD", "wishlist"),
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "5432")),
        database=os.environ.get("DB_NAME", "wishlist"),
    )


DATABASE_URL = database_url()

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
