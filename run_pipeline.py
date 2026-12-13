from orchestration.graph import research_graph


question = input("\nWhat would you like to research? ")

result = research_graph.invoke({
    "question": question,
    "research": None,
    "analysis": None,
    "report": None
})


report = result["report"]

print("\n" + "=" * 60)
print("FINAL RESEARCH REPORT")
print("=" * 60)

print("\nTOPIC:")
print(report.topic)

print("\nSUMMARY:")
print(report.summary)

print("\nKEY FINDINGS:")
for finding in report.key_findings:
    print("-", finding)

print("\nSOURCES:")
for source in report.sources:
    print("-", source)

print("\nCONCLUSION:")
print(report.conclusion)