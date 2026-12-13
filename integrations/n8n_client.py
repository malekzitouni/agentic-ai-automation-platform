
import requests
from typing import Any


# ============================================================
# 1. CONFIGURATION
# ============================================================

# Development: use this while n8n is listening for a test event.
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/research_report"

# Production: use this after activating your n8n workflow.
# N8N_WEBHOOK_URL = "http://localhost:5678/webhook/research_report"

REQUEST_TIMEOUT = 60


# ============================================================
# 2. JSON SERIALIZATION
# ============================================================

def serialize_report(report: Any) -> Any:
    """
    Convert a Pydantic model or Python object
    into JSON-compatible data.
    """

    if hasattr(report, "model_dump"):
        return report.model_dump(mode="json")

    if hasattr(report, "dict"):
        return report.dict()

    return report


# ============================================================
# 3. SEND REPORT TO N8N
# ============================================================

def send_report_to_n8n(
    question: str,
    research: str,
    analysis: str,
    report: Any
) -> dict[str, Any]:

    print("\n[n8n Client] Preparing research report...")

    # Convert report into JSON-compatible format.
    report_data = serialize_report(report)

    # Build payload.
    payload = {
        "question": question,
        "research": research,
        "analysis": analysis,
        "report": report_data
    }

    print("[n8n Client] Sending POST request...")
    print(f"[n8n Client] Webhook: {N8N_WEBHOOK_URL}")

    try:

        response = requests.post(
            url=N8N_WEBHOOK_URL,
            json=payload,
            headers={
                "Content-Type": "application/json"
            },
            timeout=REQUEST_TIMEOUT
        )

        # Raise an exception for HTTP errors.
        response.raise_for_status()

        # Parse n8n response.
        try:
            response_data = response.json()

        except ValueError:
            response_data = {
                "message": response.text
            }

        print("[n8n Client] Request successful!")
        print("[n8n Client] Response:", response_data)

        return {
            "status": "success",
            "http_status": response.status_code,
            "response": response_data
        }

    except requests.exceptions.Timeout as error:

        print("[n8n Client] Request timed out.")

        raise RuntimeError(
            f"n8n webhook timeout: {error}"
        ) from error

    except requests.exceptions.ConnectionError as error:

        print("[n8n Client] Could not connect to n8n.")

        raise RuntimeError(
            f"Could not connect to n8n: {error}"
        ) from error

    except requests.exceptions.HTTPError as error:

        print("[n8n Client] HTTP error:", error)

        raise RuntimeError(
            f"n8n returned an HTTP error: {error}"
        ) from error

    except requests.exceptions.RequestException as error:

        print("[n8n Client] Request failed:", error)

        raise RuntimeError(
            f"Failed to send report to n8n: {error}"
        ) from error


# ============================================================
# 4. LOCAL TEST
# ============================================================

if __name__ == "__main__":

    test_question = "What is Agentic AI?"

    test_research = (
        "Agentic AI systems use LLMs, "
        "tools, and workflows."
    )

    test_analysis = (
        "Agentic AI enables autonomous "
        "task execution."
    )

    test_report = {
        "title": "Introduction to Agentic AI",
        "summary": "An overview of Agentic AI.",
        "key_findings": [
            "LLMs",
            "Tool usage",
            "Autonomous workflows"
        ]
    }

    result = send_report_to_n8n(
        question=test_question,
        research=test_research,
        analysis=test_analysis,
        report=test_report
    )

    print("\nFinal n8n result:")
    print(result)
