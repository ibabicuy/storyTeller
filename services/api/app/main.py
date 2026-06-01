from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.arcs import router as arcs_router
from app.api.conversations import router as conversations_router
from app.api.projects import router as projects_router
from app.api.retrieval import router as retrieval_router
from app.db.session import create_all_tables, reset_all_tables, schema_needs_reset
from app.workers.ingestion_loop import start_ingestion_worker


@asynccontextmanager
async def lifespan(_: FastAPI):
    if os.environ.get("PYTEST_CURRENT_TEST"):
        reset_all_tables()
    elif os.environ.get("STORYTELLER_DEV_AUTO_RESET_SCHEMA") == "1" and schema_needs_reset():
        reset_all_tables()
    else:
        create_all_tables()

    worker = start_ingestion_worker()
    try:
        yield
    finally:
        if worker is not None:
            stop_event, task = worker
            stop_event.set()
            await task


app = FastAPI(title="Storyteller API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(projects_router)
app.include_router(retrieval_router)
app.include_router(arcs_router)
app.include_router(conversations_router)
