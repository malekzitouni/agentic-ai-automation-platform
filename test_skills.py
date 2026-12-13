
from agents.research_agent import (
    research_agent,
    skilled_research_agent,
)


QUESTION = """
Research the latest developments in Agentic AI.
Focus on:
- Major frameworks and technologies.
- Important capabilities and use cases.
- Current challenges and limitations.
"""


def run_test(agent, label):
    print("\n" + "=" * 70)
    print(label)
    print("=" * 70)

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": QUESTION}
        ]
    })

    for message in result["messages"]:
        message_type = type(message).__name__

        print(f"\n[{message_type}]")

        # Display tool calls made by the model
        if hasattr(message, "tool_calls") and message.tool_calls:
            for call in message.tool_calls:
                print("Tool:", call["name"])
                print("Arguments:", call["args"])

        # Display tool results
        if message_type == "ToolMessage":
            print("Tool result:")
            print(str(message.content)[:1000])

    print("\nFINAL ANSWER:")
    print(result["messages"][-1].content)


# TEST A: WITHOUT SKILL
run_test(research_agent, "TEST A - WITHOUT SKILL")

# TEST B: WITH SKILL
run_test(skilled_research_agent, "TEST B - WITH WEB_RESEARCH SKILL")
