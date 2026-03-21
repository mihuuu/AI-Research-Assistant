import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.database import (
    GeneratedOutputRecord,
    PaperRecord,
    PaperSummaryRecord,
    ResearchSession,
)
from app.models.schemas import (
    OutputType,
    Paper,
    PaperSummary,
    ResearchSessionListItem,
    ResearchSessionResponse,
    SessionStatus,
)


async def create_session(db: AsyncSession, topic: str) -> uuid.UUID:
    session = ResearchSession(topic=topic, status=SessionStatus.PENDING)
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session.id


async def update_session_status(db: AsyncSession, session_id: uuid.UUID, status: str):
    stmt = select(ResearchSession).where(ResearchSession.id == session_id)
    result = await db.execute(stmt)
    session = result.scalar_one()
    session.status = status
    await db.commit()


async def save_papers(db: AsyncSession, session_id: uuid.UUID, papers: list[Paper]):
    for paper in papers:
        record = PaperRecord(
            id=paper.id,
            session_id=session_id,
            semantic_scholar_id=paper.semantic_scholar_id,
            title=paper.title,
            authors=[{"name": a.name, "author_id": a.author_id} for a in paper.authors],
            year=paper.year,
            abstract=paper.abstract,
            url=paper.url,
            citation_count=paper.citation_count,
        )
        db.add(record)
    await db.commit()


async def save_summaries(db: AsyncSession, summaries: list[PaperSummary]):
    for summary in summaries:
        record = PaperSummaryRecord(
            paper_id=summary.paper_id,
            problem=summary.problem,
            methods=summary.methods,
            datasets=summary.datasets,
            results=summary.results,
            limitations=summary.limitations,
            key_contributions=summary.key_contributions,
        )
        db.add(record)
    await db.commit()


async def save_outputs(
    db: AsyncSession,
    session_id: uuid.UUID,
    outputs: dict[str, str],
):
    for output_type, content in outputs.items():
        if content:
            record = GeneratedOutputRecord(
                session_id=session_id,
                output_type=output_type,
                content=content,
            )
            db.add(record)
    await db.commit()


async def get_session(db: AsyncSession, session_id: uuid.UUID) -> ResearchSessionResponse | None:
    stmt = (
        select(ResearchSession)
        .where(ResearchSession.id == session_id)
        .options(
            selectinload(ResearchSession.papers).selectinload(PaperRecord.summary),
            selectinload(ResearchSession.outputs),
        )
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if not session:
        return None

    papers = [
        Paper(
            id=p.id,
            semantic_scholar_id=p.semantic_scholar_id,
            title=p.title,
            authors=p.authors or [],
            year=p.year,
            abstract=p.abstract,
            url=p.url,
            citation_count=p.citation_count,
        )
        for p in session.papers
    ]

    summaries = []
    for p in session.papers:
        if p.summary:
            summaries.append(
                PaperSummary(
                    paper_id=p.id,
                    title=p.title,
                    problem=p.summary.problem or "",
                    methods=p.summary.methods or "",
                    datasets=p.summary.datasets or "",
                    results=p.summary.results or "",
                    limitations=p.summary.limitations or "",
                    key_contributions=p.summary.key_contributions or "",
                )
            )

    outputs = {o.output_type: o.content for o in session.outputs}

    return ResearchSessionResponse(
        id=session.id,
        topic=session.topic,
        status=session.status,
        papers=papers,
        summaries=summaries,
        outputs=outputs,
        created_at=session.created_at,
        updated_at=session.updated_at,
    )


async def list_sessions(db: AsyncSession) -> list[ResearchSessionListItem]:
    stmt = (
        select(ResearchSession)
        .options(selectinload(ResearchSession.papers))
        .order_by(ResearchSession.created_at.desc())
        .limit(20)
    )
    result = await db.execute(stmt)
    sessions = result.scalars().all()

    return [
        ResearchSessionListItem(
            id=s.id,
            topic=s.topic,
            status=s.status,
            paper_count=len(s.papers),
            created_at=s.created_at,
        )
        for s in sessions
    ]
