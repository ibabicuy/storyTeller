from __future__ import annotations

import os

from fastapi import FastAPI

from app.api.projects import router as projects_router
from app.db.session import create_all_tables, reset_all_tables


app = FastAPI(title="Storyteller API")
app.include_router(projects_router)


@app.on_event("startup")
def startup() -> None:
    if os.environ.get("PYTEST_CURRENT_TEST"):
        reset_all_tables()
    else:
        create_all_tables()
