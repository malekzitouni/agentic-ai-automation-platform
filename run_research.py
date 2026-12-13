
from agents.research_agent import research_agent


def run_research(question: str):

    print("\n" + "=" * 70)
    print("USER QUESTION")
    print("=" * 70)
    print(question)

    result = research_agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    print("\n" + "=" * 70)
    print("AGENT EXECUTION TRACE")
    print("=" * 70)

    for message in result["messages"]:

        print(f"\nMessage type: {message.type}")

        # Display tool calls requested by Gemini
        if getattr(message, "tool_calls", None):
            for call in message.tool_calls:
                print(f"Tool selected: {call['name']}")
                print(f"Tool arguments: {call['args']}")

        # Display actual tool results
        if message.type == "tool":
            print("Tool result:")
            print(message.content)

    print("\n" + "=" * 70)
    print("FINAL ANSWER")
    print("=" * 70)

    print(result["messages"][-1].content)


if __name__ == "__main__":

    question = (
        "question = What is an AI agent?"
    )

    run_research(question)
