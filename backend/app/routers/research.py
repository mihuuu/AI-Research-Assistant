import asyncio
import json
import logging
import time
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from app.agents.graph import research_graph
from app.agents.state import ResearchState
from app.database import async_session, get_session
from app.models.schemas import (
    ResearchRequest,
    ResearchSessionListItem,
    ResearchSessionResponse,
)
from app.services import research_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/research", tags=["research"])

_session_events: dict[str, asyncio.Queue] = {}


async def _run_pipeline(session_id: uuid.UUID, topic: str):
    sid = str(session_id)
    queue = _session_events.get(sid)

    logger.info("[%s] ▶ Pipeline started — topic=%r", sid, topic)
    pipeline_start = time.perf_counter()

    async with async_session() as db:
        try:
            await research_service.update_session_status(db, session_id, "searching")
            if queue:
                await queue.put({"event": "status", "data": json.dumps({"status": "searching"})})

            initial_state: ResearchState = {
                "topic": topic,
                "session_id": sid,
                "papers": [],
                "summaries": [],
                "errors": [],
                "status": "searching",
            }

            final_state = None
            step_count = 0
            async for step in research_graph.astream(initial_state, stream_mode="values"):
                step_count += 1
                final_state = step
                status = step.get("status", "")
                logger.debug("[%s] Graph step %d — status=%s", sid, step_count, status)

                if status == "analyzing" and step.get("papers"):
                    await research_service.save_papers(db, session_id, step["papers"])
                    papers_data = [
                        {"id": str(p.id), "title": p.title, "year": p.year, "citation_count": p.citation_count}
                        for p in step["papers"]
                    ]
                    if queue:
                        await queue.put({"event": "papers", "data": json.dumps({"papers": papers_data})})
                        await queue.put({"event": "status", "data": json.dumps({"status": "analyzing"})})
                    await research_service.update_session_status(db, session_id, "analyzing")

                if status == "synthesizing" and step.get("summaries"):
                    await research_service.save_summaries(db, step["summaries"])
                    if queue:
                        await queue.put({"event": "summaries", "data": json.dumps({"count": len(step["summaries"])})})
                        await queue.put({"event": "status", "data": json.dumps({"status": "synthesizing"})})
                    await research_service.update_session_status(db, session_id, "synthesizing")

            elapsed = time.perf_counter() - pipeline_start

            if final_state and final_state.get("status") == "completed":
                outputs = {
                    "comparison_table": final_state.get("comparison_table", ""),
                    "common_approaches": final_state.get("common_approaches", ""),
                    "research_gaps": final_state.get("research_gaps", ""),
                    "literature_review": final_state.get("literature_review", ""),
                    "outline": final_state.get("outline", ""),
                }
                await research_service.save_outputs(db, session_id, outputs)
                await research_service.update_session_status(db, session_id, "completed")
                if queue:
                    await queue.put({"event": "status", "data": json.dumps({"status": "completed"})})
                logger.info("[%s] ✅ Pipeline completed in %.2fs (%d graph steps)", sid, elapsed, step_count)
            elif final_state:
                errors = final_state.get("errors", [])
                logger.error("[%s] ❌ Pipeline failed after %.2fs: %s", sid, elapsed, errors)
                await research_service.update_session_status(db, session_id, "failed")
                if queue:
                    await queue.put({
                        "event": "error",
                        "data": json.dumps({"errors": errors}),
                    })

        except Exception as e:
            elapsed = time.perf_counter() - pipeline_start
            logger.exception("[%s] ❌ Pipeline exception after %.2fs", sid, elapsed)
            await research_service.update_session_status(db, session_id, "failed")
            if queue:
                await queue.put({"event": "error", "data": json.dumps({"errors": [str(e)]})})
        finally:
            if queue:
                await queue.put({"event": "done", "data": json.dumps({})})


@router.post("", response_model=dict)
async def start_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_session),
):
    session_id = await research_service.create_session(db, request.topic)
    _session_events[str(session_id)] = asyncio.Queue()
    background_tasks.add_task(_run_pipeline, session_id, request.topic)
    return {"session_id": str(session_id)}


@router.get("/{session_id}/stream")
async def stream_research(session_id: str):
    queue = _session_events.get(session_id)
    if not queue:
        queue = asyncio.Queue()
        _session_events[session_id] = queue

    async def event_generator():
        try:
            while True:
                msg = await asyncio.wait_for(queue.get(), timeout=300)
                yield msg
                if msg.get("event") == "done":
                    break
        except asyncio.TimeoutError:
            yield {"event": "done", "data": json.dumps({})}
        finally:
            _session_events.pop(session_id, None)

    return EventSourceResponse(event_generator())


@router.get("/{session_id}", response_model=ResearchSessionResponse)
async def get_research(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_session),
):
    result = await research_service.get_session(db, session_id)
    if not result:
        raise HTTPException(status_code=404, detail="Research session not found")
    return result


@router.get("", response_model=list[ResearchSessionListItem])
async def list_research(db: AsyncSession = Depends(get_session)):
    return await research_service.list_sessions(db)
