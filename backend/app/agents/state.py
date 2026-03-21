from __future__ import annotations

from typing import TypedDict

from app.models.schemas import Paper, PaperSummary


class ResearchState(TypedDict, total=False):
    topic: str
    session_id: str
    papers: list[Paper]
    summaries: list[PaperSummary]
    comparison_table: str
    common_approaches: str
    research_gaps: str
    literature_review: str
    outline: str
    status: str
    errors: list[str]
