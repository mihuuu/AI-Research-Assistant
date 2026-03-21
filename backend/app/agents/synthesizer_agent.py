import logging
import time

from langchain_openai import ChatOpenAI

from app.agents.state import ResearchState
from app.config import settings
from app.models.schemas import PaperSummary, SynthesisOutput

logger = logging.getLogger(__name__)


def _build_synthesis_prompt(topic: str, summaries: list[PaperSummary]) -> str:
    papers_text = ""
    for i, s in enumerate(summaries, 1):
        papers_text += f"""
--- Paper {i}: {s.title} ---
Problem: {s.problem}
Methods: {s.methods}
Datasets: {s.datasets}
Results: {s.results}
Limitations: {s.limitations}
Key Contributions: {s.key_contributions}
"""

    return f"""You are a research synthesis expert. Given the following {len(summaries)} paper summaries on the topic "{topic}", generate 5 structured outputs.

{papers_text}

Generate the following:

1. **comparison_table**: A markdown table comparing all papers with columns: Paper Title, Problem, Method, Dataset, Key Result, Limitation. Keep each cell concise (1-2 sentences max).

2. **common_approaches**: Identify common methods, techniques, and trends across the papers. Highlight shared methodological themes, dominant paradigms, and the direction the field is moving. Write 2-3 paragraphs.

3. **research_gaps**: Identify differences in evaluation approaches, unexplored areas, contradictions between papers, and open problems. Be specific about what is missing. Write 2-3 paragraphs.

4. **literature_review**: Write a cohesive 3-5 paragraph literature review that synthesizes all papers into a narrative. It should flow naturally, cite papers by their titles, compare and contrast findings, and be suitable as a starting point for an academic paper.

5. **outline**: Create a structured research outline for a literature review document. Include section headings, key bullet points per section, and a "Future Work" section with specific suggestions based on the identified gaps."""


async def synthesize_papers_node(state: ResearchState) -> ResearchState:
    summaries = state.get("summaries", [])
    topic = state.get("topic", "")
    errors = state.get("errors", [])
    session_id = state.get("session_id", "?")

    logger.info("[%s] 📝 Synthesize node started — %d summaries", session_id, len(summaries))
    start = time.perf_counter()

    if not summaries:
        logger.warning("[%s] No summaries to synthesize", session_id)
        errors.append("No summaries to synthesize")
        return {"status": "failed", "errors": errors}

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=settings.openai_api_key,
        temperature=0.3,
    )

    try:
        structured_llm = llm.with_structured_output(SynthesisOutput)
        prompt = _build_synthesis_prompt(topic, summaries)
        logger.info("[%s]   Calling LLM for synthesis...", session_id)

        output: SynthesisOutput = await structured_llm.ainvoke(prompt)

        elapsed = time.perf_counter() - start
        logger.info("[%s] ✅ Synthesis complete (%.2fs)", session_id, elapsed)
        logger.info(
            "[%s]   Outputs: table=%d chars, review=%d chars, outline=%d chars",
            session_id,
            len(output.comparison_table),
            len(output.literature_review),
            len(output.outline),
        )

        return {
            "comparison_table": output.comparison_table,
            "common_approaches": output.common_approaches,
            "research_gaps": output.research_gaps,
            "literature_review": output.literature_review,
            "outline": output.outline,
            "status": "completed",
        }

    except Exception as e:
        elapsed = time.perf_counter() - start
        logger.error("[%s] ❌ Synthesis failed after %.2fs: %s", session_id, elapsed, e, exc_info=True)
        errors.append(f"Synthesis failed: {str(e)}")
        return {"status": "failed", "errors": errors}
