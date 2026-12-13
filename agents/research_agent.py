from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.web_search import web_search
from schemas.research_schema import ResearchReport
from skills.loader import load_skill

load_dotenv()


# --------------------------------------------------
# 1. MODEL
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
)


# --------------------------------------------------
# 2. GENERAL AGENT INSTRUCTIONS
# --------------------------------------------------

SYSTEM_PROMPT = """
You are an AI research assistant.

Your responsibilities:
- Understand the user's research question.
- Use the available web search tool when external information is needed.
- Provide accurate, clear and useful answers.
- Base factual claims on the information retrieved.
- Include source URLs when available.
- Never invent facts or sources.
"""


# --------------------------------------------------
# 3. LOAD WEB RESEARCH SKILL
# --------------------------------------------------

web_research_skill = load_skill("web_research")

SKILLED_SYSTEM_PROMPT = f"""
{SYSTEM_PROMPT}

The following is your specialized web research skill.
Follow its instructions whenever conducting web research.

--- WEB RESEARCH SKILL ---
{web_research_skill}
--- END WEB RESEARCH SKILL ---
"""


# --------------------------------------------------
# 4. AGENT WITHOUT SKILL (BASELINE)
# --------------------------------------------------

research_agent = create_agent(
    model=llm,
    tools=[web_search],
    system_prompt=SYSTEM_PROMPT,
)


# --------------------------------------------------
# 5. AGENT WITH WEB RESEARCH SKILL
# --------------------------------------------------

skilled_research_agent = create_agent(
    model=llm,
    tools=[web_search],
    system_prompt=SKILLED_SYSTEM_PROMPT,
)


# --------------------------------------------------
# 6. CONVERSATION HISTORY (BASELINE AGENT)
# --------------------------------------------------

def chat_with_research_agent(question: str, history: list | None = None):
    if history is None:
        history = []

    messages = history + [
        {"role": "user", "content": question}
    ]

    result = research_agent.invoke({"messages": messages})

    updated_history = result["messages"]
    final_answer = updated_history[-1].content

    return final_answer, updated_history


# --------------------------------------------------
# 7. STRUCTURED OUTPUT AGENT (WITH SKILL)
# --------------------------------------------------

structured_research_agent = create_agent(
    model=llm,
    tools=[web_search],
    system_prompt=SKILLED_SYSTEM_PROMPT,
    response_format=ResearchReport,
)


def generate_research_report(question: str):
    result = structured_research_agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    return result["structured_response"]