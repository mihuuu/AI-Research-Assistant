import logging
import time

from app.agents.state import ResearchState
from app.services.semantic_scholar import search_papers

logger = logging.getLogger(__name__)


async def search_papers_node(state: ResearchState) -> ResearchState:
    topic = state["topic"]
    session_id = state.get("session_id", "?")
    errors = state.get("errors", [])

    logger.info("[%s] 🔍 Search node started — topic=%r", session_id, topic)
    start = time.perf_counter()

    try:
        papers = await search_papers(topic, limit=5)
        elapsed = time.perf_counter() - start

        if not papers:
            logger.warning("[%s] Search returned 0 papers (%.2fs)", session_id, elapsed)
            errors.append(f"No papers found for topic: {topic}")
            return {"papers": [], "status": "failed", "errors": errors}

        logger.info(
            "[%s] ✅ Search complete — %d papers found (%.2fs)",
            session_id, len(papers), elapsed,
        )
        for i, p in enumerate(papers, 1):
            logger.info("[%s]   %d. %s (cited %s times)", session_id, i, p.title, p.citation_count)

        return {"papers": papers, "status": "analyzing"}

    except Exception as e:
        elapsed = time.perf_counter() - start
        logger.error("[%s] ❌ Search failed after %.2fs: %s", session_id, elapsed, e, exc_info=True)
        errors.append(f"Search failed: {str(e)}")
        return {"papers": [], "status": "failed", "errors": errors}
