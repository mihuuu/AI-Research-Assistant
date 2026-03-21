from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


# --- Enums ---

class SessionStatus(str, Enum):
    PENDING = "pending"
    SEARCHING = "searching"
    ANALYZING = "analyzing"
    SYNTHESIZING = "synthesizing"
    COMPLETED = "completed"
    FAILED = "failed"


class OutputType(str, Enum):
    COMPARISON_TABLE = "comparison_table"
    COMMON_APPROACHES = "common_approaches"
    RESEARCH_GAPS = "research_gaps"
    LITERATURE_REVIEW = "literature_review"
    OUTLINE = "outline"


# --- Request / Response ---

class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=500)


# --- Paper ---

class Author(BaseModel):
    name: str
    author_id: str | None = None


class Paper(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    semantic_scholar_id: str | None = None
    title: str
    authors: list[Author] = []
    year: int | None = None
    abstract: str | None = None
    url: str | None = None
    citation_count: int | None = None


# --- Paper Summary (structured extraction by AnalyzerAgent) ---

class PaperSummary(BaseModel):
    paper_id: uuid.UUID
    title: str
    problem: str = Field(description="The core research problem or question addressed")
    methods: str = Field(description="Key methods, models, or approaches used")
    datasets: str = Field(description="Datasets or benchmarks used for evaluation")
    results: str = Field(description="Main quantitative or qualitative results")
    limitations: str = Field(description="Stated or inferred limitations")
    key_contributions: str = Field(description="Primary contributions of the paper")


class PaperSummaryExtraction(BaseModel):
    """Schema used as OpenAI structured output for the AnalyzerAgent."""
    problem: str = Field(description="The core research problem or question addressed")
    methods: str = Field(description="Key methods, models, or approaches used")
    datasets: str = Field(description="Datasets or benchmarks used for evaluation")
    results: str = Field(description="Main quantitative or qualitative results")
    limitations: str = Field(description="Stated or inferred limitations")
    key_contributions: str = Field(description="Primary contributions of the paper")


# --- Synthesis outputs ---

class SynthesisOutput(BaseModel):
    comparison_table: str = Field(description="Markdown comparison table")
    common_approaches: str = Field(description="Common approaches and trends across papers")
    research_gaps: str = Field(description="Research gaps and open problems")
    literature_review: str = Field(description="3-5 paragraph literature review draft")
    outline: str = Field(description="Structured research outline with future work")


# --- Generated Output (stored in DB) ---

class GeneratedOutput(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    session_id: uuid.UUID
    output_type: OutputType
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


# --- Full session response ---

class ResearchSessionResponse(BaseModel):
    id: uuid.UUID
    topic: str
    status: SessionStatus
    papers: list[Paper] = []
    summaries: list[PaperSummary] = []
    outputs: dict[str, str] = {}
    created_at: datetime
    updated_at: datetime


class ResearchSessionListItem(BaseModel):
    id: uuid.UUID
    topic: str
    status: SessionStatus
    paper_count: int = 0
    created_at: datetime


# --- SSE Events ---

class SSEEvent(BaseModel):
    event: str
    data: dict
