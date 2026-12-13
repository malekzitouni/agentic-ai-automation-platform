
import asyncio
import os
import sys

from pathlib import Path
from typing import Any, AsyncIterator

from langgraph.graph import StateGraph, START, END
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

from orchestration.state import ResearchState

from agents.research_agent import llm
from agents.analysis_agent import analyze_research
from agents.report_agent import generate_report

from integrations.n8n_client import send_report_to_n8n
from utils.logger import get_logger


# ============================================================
# 1. CONFIGURATION
# ============================================================

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SERVER_PATH = (
    PROJECT_ROOT
    / "mcp_servers"
    / "research_server.py"
)


# ============================================================
# 2. RESEARCH AGENT PROMPT
# ============================================================

RESEARCH_PROMPT = """
You are a professional AI Research Agent.

Your task is to research the user's question using the
available MCP search tool.

Instructions:
- Understand the research question.
- Use research_search_web to collect relevant information.
- Search for reliable and relevant sources.
- Preserve source URLs and important findings.
- Do not invent facts or sources.
- Return a comprehensive research summary.
"""


# ============================================================
# 3. RESEARCH NODE
# ============================================================

async def research_node(
    state: ResearchState,
    research_agent
) -> dict[str, Any]:

    logger.info("Starting research node")

    try:
        question = state["question"]

        logger.info("Research question received")

        result = await research_agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        })

        research = result["messages"][-1].content

        if not isinstance(research, str):
            research = str(research)

        logger.info("Research node completed successfully")

        return {
            "research": research
        }

    except Exception:
        logger.exception("Research node failed")
        raise


# ============================================================
# 4. ANALYSIS NODE
# ============================================================

def analysis_node(
    state: ResearchState
) -> dict[str, Any]:

    logger.info("Starting analysis node")

    try:
        research = state["research"]

        if not research:
            raise ValueError("Research content is missing.")

        analysis = analyze_research(research)

        logger.info("Analysis node completed successfully")

        return {
            "analysis": analysis
        }

    except Exception:
        logger.exception("Analysis node failed")
        raise


# ============================================================
# 5. REPORT NODE
# ============================================================

def report_node(
    state: ResearchState
) -> dict[str, Any]:

    logger.info("Starting report node")

    try:
        research = state["research"]
        analysis = state["analysis"]

        if not research:
            raise ValueError("Research content is missing.")

        if not analysis:
            raise ValueError("Analysis content is missing.")

        report = generate_report(
            research_content=research,
            analysis=analysis
        )

        logger.info("Report node completed successfully")

        return {
            "report": report
        }

    except Exception:
        logger.exception("Report node failed")
        raise


# ============================================================
# 6. SAVE REPORT TO GOOGLE DRIVE THROUGH N8N
# ============================================================

def save_to_drive_node(
    state: ResearchState
) -> dict[str, Any]:

    logger.info("Starting Google Drive save node")

    try:
        n8n_response = send_report_to_n8n(
            question=state["question"],
            research=state["research"],
            analysis=state["analysis"],
            report=state["report"]
        )

        if n8n_response["status"] == "skipped":
            logger.warning("Google Drive storage skipped")

            return {
                "n8n_response": n8n_response,
                "drive_status": "skipped"
            }

        logger.info("Report successfully sent to n8n")

        return {
            "n8n_response": n8n_response,
            "drive_status": "sent_to_n8n"
        }

    except Exception:
        logger.exception("Google Drive save node failed")
        raise


# ============================================================
# 7. BUILD LANGGRAPH WORKFLOW
# ============================================================

def build_research_graph(research_agent):

    builder = StateGraph(ResearchState)

    # Research node needs access to the MCP-connected agent.
    async def run_research_node(state: ResearchState):

        return await research_node(
            state,
            research_agent
        )

    # Register nodes.
    builder.add_node(
        "research",
        run_research_node
    )

    builder.add_node(
        "analysis",
        analysis_node
    )

    builder.add_node(
        "report",
        report_node
    )

    builder.add_node(
        "save_to_drive",
        save_to_drive_node
    )

    # Define execution order.
    builder.add_edge(START, "research")
    builder.add_edge("research", "analysis")
    builder.add_edge("analysis", "report")
    builder.add_edge("report", "save_to_drive")
    builder.add_edge("save_to_drive", END)

    logger.info("LangGraph workflow constructed successfully")

    return builder.compile()


# ============================================================
# 8. STREAMING WORKFLOW
# ============================================================

async def stream_research_workflow(
    question: str
) -> AsyncIterator[dict[str, Any]]:

    # Validate user input.
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    logger.info("Starting research workflow")

    try:
        # ----------------------------------------------------
        # MCP SERVER CONFIGURATION
        # ----------------------------------------------------

        # Explicitly pass environment variables to the
        # MCP subprocess, including TAVILY_API_KEY.

        mcp_server_config = {
            "mcpServers": {
                "research": {
                    "command": sys.executable,
                    "args": [str(SERVER_PATH)],
                    "cwd": str(PROJECT_ROOT),
                    "env": os.environ.copy()
                }
            }
        }

        # Keep MCP session alive throughout graph execution.
        async with MCPAdapter(mcp_server_config) as adapter:

            # ----------------------------------------
            # Discover MCP tools
            # ----------------------------------------

            mcp_tools = await adapter.list_tools()

            logger.info(
                "Discovered %s MCP tools",
                len(mcp_tools)
            )

            for tool in mcp_tools:
                logger.debug(
                    "Available MCP tool: %s",
                    tool.name
                )

            # ----------------------------------------
            # Select search_web MCP tool
            # ----------------------------------------

            search_tool = next(
    (tool for tool in mcp_tools if tool.name == "search_web"),
    None
)

            if search_tool is None:
                raise RuntimeError(
                    "MCP tool 'research_search_web' was not found. "
                    f"Available tools: {[tool.name for tool in mcp_tools]}"
                )

            logger.info(
                "MCP research_search_web tool selected"
            )

            # ----------------------------------------
            # Create Research Agent
            # ----------------------------------------

            research_agent = create_agent(
                model=llm,
                tools=[search_tool],
                system_prompt=RESEARCH_PROMPT
            )

            logger.info("Research agent initialized")

            # ----------------------------------------
            # Build LangGraph
            # ----------------------------------------

            research_graph = build_research_graph(
                research_agent
            )

            # ----------------------------------------
            # Initial workflow state
            # ----------------------------------------

            initial_state: ResearchState = {
                "question": question,
                "research": None,
                "analysis": None,
                "report": None,
                "n8n_response": None,
                "drive_status": None
            }

            final_state = initial_state.copy()

            # ----------------------------------------
            # Stream node updates
            # ----------------------------------------

            async for update in research_graph.astream(
                initial_state,
                stream_mode="updates"
            ):

                for node_name, node_output in update.items():

                    logger.info(
                        "LangGraph node completed: %s",
                        node_name
                    )

                    # Accumulate updated state.
                    final_state.update(node_output)

                    # Emit node completion event.
                    yield {
                        "type": "node_completed",
                        "node": node_name,
                        "output": node_output,
                        "state": final_state.copy()
                    }

            # ----------------------------------------
            # Final workflow result
            # ----------------------------------------

            logger.info(
                "Research workflow completed successfully"
            )

            yield {
                "type": "workflow_completed",
                "result": final_state
            }

    except Exception:
        logger.exception("Research workflow failed")
        raise


# ============================================================
# 9. NORMAL WORKFLOW EXECUTION
# ============================================================

async def run_research_workflow(
    question: str
) -> dict[str, Any]:

    result = None

    async for event in stream_research_workflow(question):

        if event["type"] == "workflow_completed":
            result = event["result"]

    if result is None:
        raise RuntimeError(
            "Workflow did not return a result."
        )

    return result


# ============================================================
# 10. GRAPH VISUALIZATION
# ============================================================

def get_graph_mermaid():

    return """
    graph TD

        START --> RESEARCH
        RESEARCH --> ANALYSIS
        ANALYSIS --> REPORT
        REPORT --> SAVE
        SAVE --> END

        RESEARCH["Research Agent<br/>LangChain + Gemini + MCP"]

        ANALYSIS["Analysis Agent<br/>Gemini"]

        REPORT["Report Agent<br/>Pydantic Structured Output"]

        SAVE["Save to Google Drive<br/>Python + n8n"]
    """


# ============================================================
# 11. LOCAL TEST
# ============================================================

if __name__ == "__main__":

    question = (
        "Research the latest developments in Agentic AI, "
        "including multi-agent systems, MCP, and agentic workflows."
    )

    logger.info("=" * 60)
    logger.info("AGENTIC AI AUTOMATION PLATFORM")
    logger.info("=" * 60)

    logger.info("Research question: %s", question)

    result = asyncio.run(
        run_research_workflow(question)
    )

    # ----------------------------------------
    # Display final report
    # ----------------------------------------

    logger.info("=" * 60)
    logger.info("FINAL RESEARCH REPORT")
    logger.info("=" * 60)

    report = result["report"]

    if hasattr(report, "model_dump_json"):
        print(report.model_dump_json(indent=2))
    else:
        print(report)

    # ----------------------------------------
    # Display Google Drive result
    # ----------------------------------------

    logger.info("=" * 60)
    logger.info("GOOGLE DRIVE STATUS")
    logger.info("=" * 60)

    print("Status:", result.get("drive_status"))

    print("\nn8n Response:")
    print(result.get("n8n_response"))
