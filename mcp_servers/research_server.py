
import os
import sys
import json
import logging

from pathlib import Path
from dotenv import load_dotenv
from tavily import TavilyClient

try: 
    from mcp.server.fastmcp import FastMCP  # type: ignore[import-not-found]
except ModuleNotFoundError:
    try:
        from fastmcp import FastMCP  # type: ignore[import-not-found]
    except ModuleNotFoundError as exc:
        raise ImportError(
            "The MCP SDK is not installed. Install 'mcp' or 'fastmcp'."
        ) from exc


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr
)

logger = logging.getLogger(__name__)


# ============================================================
# 2. IMPORT EXISTING AGENTS
# ============================================================

from agents.analysis_agent import analyze_research
from agents.report_agent import generate_report


# ============================================================
# 3. INITIALIZE MCP SERVER
# ============================================================

mcp = FastMCP("Research MCP Server")


# ============================================================
# 4. INITIALIZE TAVILY CLIENT
# ============================================================

def get_tavily_client():

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing.")

    return TavilyClient(api_key=api_key)


# ============================================================
# 5. FORMAT AGENT OUTPUT
# ============================================================

def convert_to_text(result):

    if isinstance(result, str):
        return result

    if hasattr(result, "model_dump_json"):
        return result.model_dump_json(indent=2)

    if hasattr(result, "model_dump"):
        return json.dumps(
            result.model_dump(),
            indent=2,
            ensure_ascii=False
        )

    return json.dumps(
        result,
        indent=2,
        ensure_ascii=False,
        default=str
    )


# ============================================================
# 6. TOOL 1: SEARCH WEB
# ============================================================

@mcp.tool()
def search_web(
    query: str,
    max_results: int = 5
) -> str:
    """
    Search the internet using Tavily.

    Args:
        query: Research question or search query.
        max_results: Maximum number of search results.

    Returns:
        Search results containing titles, URLs and content.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10.")

    logger.info("Searching web: %s", query)

    client = get_tavily_client()

    response = client.search(
        query=query,
        max_results=max_results
    )

    results = response.get("results", [])

    formatted_results = [
        {
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content")
        }
        for item in results
    ]

    return json.dumps(
        formatted_results,
        indent=2,
        ensure_ascii=False
    )


# ============================================================
# 7. TOOL 2: ANALYZE RESEARCH
# ============================================================

@mcp.tool()

def analyze_text(research_content: str) -> str:
    """
    Analyze research information using the existing Analysis Agent.

    Args:
        research_content: Research content to analyze.

    Returns:
        Structured analysis.
    """

    if not research_content.strip():
        raise ValueError("Research content cannot be empty.")

    logger.info("Executing Analysis Agent...")

    result = analyze_research(research_content)

    return convert_to_text(result)


# ============================================================
# 8. TOOL 3: GENERATE RESEARCH REPORT
# ============================================================

@mcp.tool()
def generate_research_report(
    research_content: str,
    analysis: str
) -> str:
    """
    Generate a structured research report using the Report Agent.

    Args:
        research_content: Original research results.
        analysis: Analysis of the research.

    Returns:
        Structured research report.
    """

    if not research_content.strip():
        raise ValueError("Research content cannot be empty.")

    if not analysis.strip():
        raise ValueError("Analysis cannot be empty.")

    logger.info("Executing Report Agent...")

    report = generate_report(
        research_content=research_content,
        analysis=analysis
    )

    return convert_to_text(report)


# ============================================================
# 9. START MCP SERVER
# ============================================================

if __name__ == "__main__":

    logger.info("Research MCP Server started.")

    mcp.run(transport="stdio")
