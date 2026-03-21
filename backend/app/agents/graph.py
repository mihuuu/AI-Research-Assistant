import logging

from langgraph.graph import END, START, StateGraph

from app.agents.analyzer_agent import analyze_papers_node
from app.agents.search_agent import search_papers_node
from app.agents.state import ResearchState
from app.agents.synthesizer_agent import synthesize_papers_node

logger = logging.getLogger(__name__)


def should_continue(state: ResearchState) -> str:
    status = state.get("status")
    session_id = state.get("session_id", "?")
    if status == "failed":
        errors = state.get("errors", [])
        logger.warning("[%s] Graph routing → END (status=failed, errors=%s)", session_id, errors)
        return END
    logger.info("[%s] Graph routing → continue (status=%s)", session_id, status)
    return "continue"


def build_research_graph() -> StateGraph:
    logger.info("Building research agent graph: search → analyze → synthesize")

    graph = StateGraph(ResearchState)

    graph.add_node("search", search_papers_node)
    graph.add_node("analyze", analyze_papers_node)
    graph.add_node("synthesize", synthesize_papers_node)

    graph.add_edge(START, "search")
    graph.add_conditional_edges(
        "search",
        should_continue,
        {"continue": "analyze", END: END},
    )
    graph.add_conditional_edges(
        "analyze",
        should_continue,
        {"continue": "synthesize", END: END},
    )
    graph.add_edge("synthesize", END)

    return graph.compile()


research_graph = build_research_graph()
