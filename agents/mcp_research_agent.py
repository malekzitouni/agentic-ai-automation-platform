
import asyncio

from pathlib import Path

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

from agents.research_agent import llm


# ============================================================
# 1. SERVER CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SERVER_PATH = (
    PROJECT_ROOT
    / "mcp_servers"
    / "research_server.py"
)


# ============================================================
# 2. SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are an autonomous research assistant.

You have access to research tools through MCP.

Your responsibilities:

1. Understand the user's research request.
2. Use search_web to collect relevant information.
3. Use analyze_text to analyze the collected information.
4. Use generate_research_report to create a final report.
5. Return the final report to the user.

Important rules:

- Use the available tools when necessary.
- Do not invent search results.
- Preserve source URLs.
- Do not generate the report before obtaining the analysis.
- Provide a clear and structured final answer.
"""


# ============================================================
# 3. MCP-POWERED RESEARCH AGENT
# ============================================================

async def run_mcp_research_agent(question: str):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # MCPAdapter manages the MCP connection.
    async with MCPAdapter(SERVER_PATH) as adapter:

        # Discover MCP tools and convert them
        # into LangChain-compatible tools.
        tools = await adapter.list_tools()

        print("\nAvailable MCP tools:")

        for tool in tools:
            print(f"- {tool.name}")

        # Create LangChain agent
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=SYSTEM_PROMPT
        )

        # Invoke the agent
        result = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": question
                    }
                ]
            }
        )

        # Retrieve final assistant message
        final_message = result["messages"][-1]

        return final_message.content


# ============================================================
# 4. TEST EXECUTION
# ============================================================

if __name__ == "__main__":

    question = (
        "Research the latest developments in Agentic AI, "
        "analyze the main trends, and generate a report."
    )

    print("Starting MCP Research Agent...")

    response = asyncio.run(
        run_mcp_research_agent(question)
    )

    print("\n" + "=" * 60)
    print("MCP-POWERED AI AGENT")
    print("=" * 60)

    print(response)
