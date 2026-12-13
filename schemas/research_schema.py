
from pydantic import BaseModel, Field


class ResearchReport(BaseModel):
    """
    Structured output representing a research report.
    """

    topic: str = Field(
        description="The main research topic."
    )

    summary: str = Field(
        description="A concise summary of the research."
    )

    key_findings: list[str] = Field(
        description="The most important findings."
    )

    sources: list[str] = Field(
        description="URLs of sources used during research."
    )

    conclusion: str = Field(
        description="The final conclusion of the research."
    )
