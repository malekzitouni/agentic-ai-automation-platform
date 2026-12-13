
import asyncio
import sys

from pathlib import Path

try:
    from mcp import ClientSession, StdioServerParameters  # type: ignore[import-not-found]
    from mcp.client.stdio import stdio_client  # type: ignore[import-not-found]
except ImportError as exc:
    raise ImportError(
        "The 'mcp' package is required. Install it with: pip install mcp"
    ) from exc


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
# 2. MCP SERVER PARAMETERS
# ============================================================

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)]
)


# ============================================================
# 3. EXTRACT TEXT FROM MCP RESULT
# ============================================================

def extract_text(result):

    texts = []

    for content in result.content:

        if hasattr(content, "text"):
            texts.append(content.text)

    return "\n".join(texts)


# ============================================================
# 4. CALL MCP TOOL
# ============================================================

async def execute_tool(session, tool_name, arguments):

    result = await session.call_tool(
        tool_name,
        arguments=arguments
    )

    if result.isError:
        raise RuntimeError(
            f"MCP tool failed: {extract_text(result)}"
        )

    return extract_text(result)


# ============================================================
# 5. MAIN CLIENT
# ============================================================

async def main():

    print("Starting MCP Client...")

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):  

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # Initialize communication
            await session.initialize()

            print("\nConnected to MCP Server!")

            # ------------------------------------------------
            # TOOL DISCOVERY
            # ------------------------------------------------

            response = await session.list_tools()

            print("\nDiscovered MCP Tools:")

            for tool in response.tools:

                print(f"\nTool: {tool.name}")
                print(f"Description: {tool.description}")
                print(f"Input schema: {tool.inputSchema}")

            # ------------------------------------------------
            # TOOL 1: WEB SEARCH
            # ------------------------------------------------

            print("\nExecuting web search...")

            research = await execute_tool(
                session,
                "search_web",
                {
                    "query": "Latest developments in Agentic AI",
                    "max_results": 5
                }
            )

            print("\nResearch results received!")

            # ------------------------------------------------
            # TOOL 2: ANALYSIS
            # ------------------------------------------------

            print("\nExecuting analysis...")

            analysis = await execute_tool(
                session,
                "analyze_text",
                {
                    "research_content": research
                }
            )

            print("\nAnalysis completed!")

            # ------------------------------------------------
            # TOOL 3: REPORT GENERATION
            # ------------------------------------------------

            print("\nGenerating report...")

            report = await execute_tool(
                session,
                "generate_research_report",
                {
                    "research_content": research,
                    "analysis": analysis
                }
            )

            print("\n" + "=" * 60)
            print("FINAL RESEARCH REPORT")
            print("=" * 60)

            print(report)

            print("\nMCP WORKFLOW COMPLETED!")


# ============================================================
# 6. ENTRY POINT
# ============================================================

if __name__ == "__main__":

    asyncio.run(main())
