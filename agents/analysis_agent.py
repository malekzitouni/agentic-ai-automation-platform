from agents.research_agent import llm


ANALYSIS_PROMPT = """
You are an AI Analysis Agent.

Analyze the research provided to you.

Your tasks:
- Identify the most important findings.
- Compare technologies and approaches.
- Identify advantages and limitations.
- Detect missing or conflicting information.
- Organize the analysis clearly.

Do not invent information.
"""


def analyze_research(research_content: str) -> str:

    response = llm.invoke([
        ("system", ANALYSIS_PROMPT),
        ("human", f"Analyze this research:\n\n{research_content}") #user message 
    ])

    content = response.content

    if isinstance(content, str):
        return content

    return "\n".join(
        str(item) for item in content
    )