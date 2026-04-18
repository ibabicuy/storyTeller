"""Seed the database with a demo project on first startup.

Skipped when a project already exists or during tests.
"""
from __future__ import annotations

import os

from sqlalchemy.orm import Session

from app.db.models import Project
from app.demo_projects import create_demo_project


def seed_demo_project(session: Session) -> None:
    """Create the demo project if the database is empty."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    existing = session.query(Project).first()
    if existing is not None:
        return

    create_demo_project(session, "lantern_dossier")
