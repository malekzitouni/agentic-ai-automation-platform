
import asyncio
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


# ============================================================
# 1. CONFIGURATION
# ============================================================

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
- Use search_web to collect relevant information.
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

    print("\n[Research Agent] Searching through MCP...")

    result = await research_agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": state["question"]
            }
        ]
    })

    research = result["messages"][-1].content

    if not isinstance(research, str):
        research = str(research)

    return {
        "research": research
    }


# ============================================================
# 4. ANALYSIS NODE
# ============================================================

def analysis_node(
    state: ResearchState
) -> dict[str, Any]:

    print("\n[Analysis Agent] Analyzing findings...")

    research = state["research"]

    if not research:
        raise ValueError("Research content is missing.")

    analysis = analyze_research(research)

    return {
        "analysis": analysis
    }


# ============================================================
# 5. REPORT NODE
# ============================================================

def report_node(
    state: ResearchState
) -> dict[str, Any]:

    print("\n[Report Agent] Generating report...")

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

    return {
        "report": report
    }


# ============================================================
# 6. SAVE TO GOOGLE DRIVE NODE (n8n)
# ============================================================

def save_to_drive_node(
    state: ResearchState
) -> dict[str, Any]:

    print("\n[n8n] Sending research report to Google Drive...")

    question = state["question"]
    research = state["research"]
    analysis = state["analysis"]
    report = state["report"]

    # Validate required data.
    if not research:
        raise ValueError("Research content is missing.")

    if not analysis:
        raise ValueError("Analysis content is missing.")

    if report is None:
        raise ValueError("Report is missing.")

    # Send the complete research data to n8n.
    n8n_response = send_report_to_n8n(
        question=question,
        research=research,
        analysis=analysis,
        report=report
    )

    print("\n[n8n] Response received:")
    print(n8n_response)

    # The client raises an exception for HTTP failures.
    # A successful response means n8n accepted the request.
    return {
        "n8n_response": n8n_response,
        "drive_status": "saved"
    }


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

    # Keep MCP session alive throughout graph execution.
    async with MCPAdapter(SERVER_PATH) as adapter:

        # ----------------------------------------
        # Discover MCP tools
        # ----------------------------------------

        mcp_tools = await adapter.list_tools()

        print("\n[MCP] Available tools:")

        for tool in mcp_tools:
            print(f"- {tool.name}")

        # Select search_web.
        search_tool = next(
            (
                tool for tool in mcp_tools
                if tool.name == "search_web"
            ),
            None
        )

        if search_tool is None:
            raise RuntimeError(
                "MCP tool 'search_web' was not found."
            )

        # ----------------------------------------
        # Create Research Agent
        # ----------------------------------------

        research_agent = create_agent(
            model=llm,
            tools=[search_tool],
            system_prompt=RESEARCH_PROMPT
        )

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

                print(f"\n[LangGraph] Node completed: {node_name}")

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

        yield {
            "type": "workflow_completed",
            "result": final_state
        }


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

    print("\n" + "=" * 60)
    print("AGENTIC AI AUTOMATION PLATFORM")
    print("=" * 60)

    print(f"\nResearch Question: {question}")

    result = asyncio.run(
        run_research_workflow(question)
    )

    # ----------------------------------------
    # Display final report
    # ----------------------------------------

    print("\n" + "=" * 60)
    print("FINAL RESEARCH REPORT")
    print("=" * 60)

    report = result["report"]

    if hasattr(report, "model_dump_json"):
        print(report.model_dump_json(indent=2))
    else:
        print(report)

    # ----------------------------------------
    # Display Google Drive result
    # ----------------------------------------

    print("\n" + "=" * 60)
    print("GOOGLE DRIVE STATUS")
    print("=" * 60)

    print("Status:", result.get("drive_status"))

    print("\nn8n Response:")
    print(result.get("n8n_response"))
