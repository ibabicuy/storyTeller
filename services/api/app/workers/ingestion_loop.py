from __future__ import annotations

import asyncio
import os
from collections.abc import Awaitable, Callable

from app.db.session import get_db_session
from app.repositories.processing_runs import claim_next_queued_run
from app.services.ingestion_pipeline import execute_processing_run

WorkerTaskFactory = Callable[[Awaitable[None]], asyncio.Task[None]]

_POLL_INTERVAL_SECONDS = 0.25


async def run_ingestion_worker(stop_event: asyncio.Event) -> None:
    while not stop_event.is_set():
        processed = run_ingestion_worker_once()
        if processed:
            continue

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=_POLL_INTERVAL_SECONDS)
        except TimeoutError:
            continue


def run_ingestion_worker_once() -> bool:
    session = get_db_session()
    try:
        run = claim_next_queued_run(session)
        if run is None:
            return False

        execute_processing_run(session, run)
        return True
    finally:
        session.close()


def should_start_ingestion_worker() -> bool:
    return os.environ.get("PYTEST_CURRENT_TEST") is None and os.environ.get(
        "STORYTELLER_ENABLE_INGESTION_WORKER", "1"
    ) != "0"


def start_ingestion_worker(
    create_task: WorkerTaskFactory | None = None,
) -> tuple[asyncio.Event, asyncio.Task[None]] | None:
    if not should_start_ingestion_worker():
        return None

    stop_event = asyncio.Event()
    task_factory = create_task or asyncio.create_task
    task = task_factory(run_ingestion_worker(stop_event))
    return stop_event, task
