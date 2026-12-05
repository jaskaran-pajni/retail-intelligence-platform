"""Database engine and dependency. One transaction per request."""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()


class Base(DeclarativeBase):
    pass


def database_url() -> str:
    url = os.getenv("DATABASE_URL", "sqlite:///./data/retail.db")
    if url.startswith("sqlite:///") and url != "sqlite:///:memory:":
        file_path = url.removeprefix("sqlite:///")
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    return url


@lru_cache(maxsize=1)
def get_engine():
    url = database_url()
    return create_engine(
        url,
        connect_args={"check_same_thread": False} if url.startswith("sqlite:") else {},
        pool_pre_ping=True,
    )


@lru_cache(maxsize=1)
def session_factory():
    return sessionmaker(bind=get_engine(), expire_on_commit=False, autoflush=False)


def get_db():
    db = session_factory()()
    try:
        yield db
    finally:
        db.close()


def create_schema():
    from api import models  # noqa: F401 -- import required to register models
    Base.metadata.create_all(bind=get_engine())
