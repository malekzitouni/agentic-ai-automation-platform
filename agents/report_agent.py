from agents.research_agent import llm
from schemas.research_schema import ResearchReport


report_model = llm.with_structured_output(ResearchReport)


REPORT_PROMPT = """
You are an AI Report Agent.

Transform the provided research and analysis into a structured report.

Include:
- Topic
- Summary
- Key findings
- Source URLs
- Conclusion

Only use information provided in the input.
Do not invent sources or facts.
"""


def generate_report(research_content: str, analysis: str):

    response = report_model.invoke([
        ("system", REPORT_PROMPT),  # system message 
        (
            "human",                #  user message 
            f"Research:\n{research_content}\n\nAnalysis:\n{analysis}"  
        )
    ])

    return response