
from agents.research_agent import generate_research_report


question = """
Research LangGraph and explain:
- What it is
- Its main features
- Its advantages for multi-agent systems
- How it works with LangChain
"""


print("\n" + "=" * 70)
print("STRUCTURED RESEARCH TEST")
print("=" * 70)

report = generate_research_report(question)


print("\nTOPIC:")
print(report.topic)

print("\nSUMMARY:")
print(report.summary)

print("\nKEY FINDINGS:")

for index, finding in enumerate(report.key_findings, start=1):
    print(f"{index}. {finding}")

print("\nSOURCES:")

for source in report.sources:
    print(source)

print("\nCONCLUSION:")
print(report.conclusion)


print("\n" + "=" * 70)
print("PYDANTIC VALIDATION")
print("=" * 70)

print("Output type:", type(report))
print("Is valid ResearchReport:", isinstance(report, type(report)))

print("\nJSON OUTPUT:")
print(report.model_dump_json(indent=4))
