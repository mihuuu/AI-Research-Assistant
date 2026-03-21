import asyncio
import logging
import time

from langchain_openai import ChatOpenAI

from app.agents.state import ResearchState
from app.config import settings
from app.models.schemas import Paper, PaperSummary, PaperSummaryExtraction

logger = logging.getLogger(__name__)


def _build_analysis_prompt(paper: Paper) -> str:
    authors_str = ", ".join(a.name for a in paper.authors[:5])
    return f"""Analyze the following academic paper and extract a structured summary.

Title: {paper.title}
Authors: {authors_str}
Year: {paper.year or "Unknown"}
Abstract: {paper.abstract or "No abstract available."}

Extract the following fields. Be concise but specific. If information is not available in the abstract, make a reasonable inference and note the uncertainty."""


async def _analyze_single_paper(llm: ChatOpenAI, paper: Paper, index: int, session_id: str) -> PaperSummary:
    logger.info("[%s]   Analyzing paper %d: %s", session_id, index, paper.title)
    start = time.perf_counter()

    structured_llm = llm.with_structured_output(PaperSummaryExtraction)
    prompt = _build_analysis_prompt(paper)
    extraction: PaperSummaryExtraction = await structured_llm.ainvoke(prompt)

    elapsed = time.perf_counter() - start
    logger.info("[%s]   ✅ Paper %d analyzed (%.2fs)", session_id, index, elapsed)

    return PaperSummary(
        paper_id=paper.id,
        title=paper.title,
        problem=extraction.problem,
        methods=extraction.methods,
        datasets=extraction.datasets,
        results=extraction.results,
        limitations=extraction.limitations,
        key_contributions=extraction.key_contributions,
    )


async def analyze_papers_node(state: ResearchState) -> ResearchState:
    papers = state.get("papers", [])
    errors = state.get("errors", [])
    session_id = state.get("session_id", "?")

    logger.info("[%s] 🧠 Analyze node started — %d papers to analyze", session_id, len(papers))
    start = time.perf_counter()

    if not papers:
        logger.warning("[%s] No papers to analyze", session_id)
        errors.append("No papers to analyze")
        return {"summaries": [], "status": "failed", "errors": errors}

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=settings.openai_api_key,
        temperature=0.1,
    )

    tasks = [_analyze_single_paper(llm, paper, i, session_id) for i, paper in enumerate(papers, 1)]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    summaries: list[PaperSummary] = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.error("[%s]   ❌ Paper %d failed: %s", session_id, i + 1, result)
            errors.append(f"Failed to analyze paper '{papers[i].title}': {str(result)}")
        else:
            summaries.append(result)

    elapsed = time.perf_counter() - start

    if not summaries:
        logger.error("[%s] ❌ All analyses failed (%.2fs)", session_id, elapsed)
        return {"summaries": [], "status": "failed", "errors": errors}

    logger.info(
        "[%s] ✅ Analyze complete — %d/%d papers succeeded (%.2fs)",
        session_id, len(summaries), len(papers), elapsed,
    )
    return {"summaries": summaries, "status": "synthesizing", "errors": errors}
