from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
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
    if DATABASE_URL.startswith("postgresql"):
        with engine.begin() as connection:
            connection.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            connection.execute(text("CREATE SCHEMA public"))
    else:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def schema_needs_reset() -> bool:
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    if not table_names:
        return False

    required_columns = {
        "project": {"active_revision_id"},
        "processing_run": {"run_kind", "stage", "source_kind"},
    }

    for table_name, columns in required_columns.items():
        if table_name not in table_names:
            return True
        present_columns = {column["name"] for column in inspector.get_columns(table_name)}
        if not columns.issubset(present_columns):
            return True

    return False


def get_db_session() -> Session:
    return SessionLocal()
