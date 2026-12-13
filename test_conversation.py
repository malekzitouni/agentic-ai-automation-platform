
from agents.research_agent import chat_with_research_agent


# =====================================================
# INITIALIZE CONVERSATION
# =====================================================

history = []


# =====================================================
# INTERACTION 1
# =====================================================

print("\n\n### INTERACTION 1 ###")

question = "What is LangGraph?"

answer, history = chat_with_research_agent(
    question=question,
    history=history
)

print("\nASSISTANT:")
print(answer)


# =====================================================
# INTERACTION 2
# =====================================================

print("\n\n### INTERACTION 2 ###")

question = "How is it different from LangChain?"

answer, history = chat_with_research_agent(
    question=question,
    history=history
)

print("\nASSISTANT:")
print(answer)


# =====================================================
# INTERACTION 3
# =====================================================

print("\n\n### INTERACTION 3 ###")

question = "Give me a practical example of using both together."

answer, history = chat_with_research_agent(
    question=question,
    history=history
)

print("\nASSISTANT:")
print(answer)


# =====================================================
# DISPLAY CONVERSATION HISTORY
# =====================================================

print("\n\n" + "=" * 60)
print("FINAL CONVERSATION HISTORY")
print("=" * 60)

for index, message in enumerate(history):

    print(f"\nMessage {index + 1}")
    print(f"Role: {message.type}")

    if message.type == "ai":

        if message.tool_calls:
            print("Tool calls:", message.tool_calls)

    print("Content:", str(message.content)[:500])

print("\nTotal messages:", len(history))
