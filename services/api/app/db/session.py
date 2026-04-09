from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Base


def _default_db_url() -> str:
    db_path = Path(__file__).resolve().parents[2] / ".data" / "storyteller.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite+pysqlite:///{db_path}"


DATABASE_URL = os.environ.get("STORYTELLER_DATABASE_URL", _default_db_url())

engine = create_engine(
    DATABASE_URL,
    future=True,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def create_all_tables() -> None:
    Base.metadata.create_all(bind=engine)


def reset_all_tables() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def get_db_session() -> Session:
    return SessionLocal()
