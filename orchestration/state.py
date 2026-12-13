
from typing import TypedDict, Any
from schemas.research_schema import ResearchReport


class ResearchState(TypedDict):
    """
    Shared state passed between LangGraph nodes.
    """

    # User input
    question: str

    # Research Agent output
    research: str | None

    # Analysis Agent output
    analysis: str | None

    # Report Agent output
    report: ResearchReport | None

    # n8n integration output
    n8n_response: dict[str, Any] | None

    # Google Drive storage status
    drive_status: str | None
