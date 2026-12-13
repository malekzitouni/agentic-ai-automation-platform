
import os
import json

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain_core.tools import tool

load_dotenv()

tavily_api_key = os.getenv("TAVILY_API_KEY")

if not tavily_api_key:
    raise ValueError("TAVILY_API_KEY not found in .env")

tavily_client = TavilyClient(api_key=tavily_api_key)


@tool

# LangChain decorator that converts a regular Python function into a tool that an LLM can call. The tool can be invoked by the LLM when it needs to perform a specific action, such as searching the web.
def web_search(query: str) -> str:
    """
    Search the internet for recent and relevant information.

    Args:
        query: The search query describing the information needed.

    Returns:
        Search results containing titles, URLs and content.
    """

    print(f"\n[TOOL EXECUTION] web_search")
    print(f"[TOOL INPUT] query = {query}")

    response = tavily_client.search(
        query=query,
        max_results=5,
        search_depth="advanced"
    )

    results = response.get("results", [])

    formatted_results = []

    for result in results:
        formatted_results.append({
            "title": result.get("title"),
            "url": result.get("url"),
            "content": result.get("content")
        })

    print(f"[TOOL OUTPUT] Retrieved {len(formatted_results)} results")

    return json.dumps(formatted_results, ensure_ascii=False, indent=2)
