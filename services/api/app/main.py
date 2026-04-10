from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.projects import router as projects_router
from app.db.session import create_all_tables, reset_all_tables


app = FastAPI(title="Storyteller API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(projects_router)


@app.on_event("startup")
def startup() -> None:
    if os.environ.get("PYTEST_CURRENT_TEST"):
        reset_all_tables()
    else:
        create_all_tables()
