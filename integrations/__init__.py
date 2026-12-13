
import requests
from typing import Any


N8N_WEBHOOK_URL = "http://localhost:5678/webhook-test/research_report"


def send_report_to_n8n(
    question: str,
    research: str,
    analysis: str,
    report: Any
) -> dict:

    # Convert Pydantic report into a JSON-compatible dictionary
    if hasattr(report, "model_dump"):
        report_data = report.model_dump()
    else:
        report_data = report

    payload = {
        "question": question,
        "research": research,
        "analysis": analysis,
        "report": report_data
    }

    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        try:
            return response.json()
        except ValueError:
            return {
                "status": "success",
                "message": response.text
            }

    except requests.RequestException as error:
        raise RuntimeError(
            f"Failed to send report to n8n: {error}"
        ) from error
