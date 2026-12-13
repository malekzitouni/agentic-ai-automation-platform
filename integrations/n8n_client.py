
import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

from utils.logger import get_logger

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

logger = get_logger(__name__)

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")
REQUEST_TIMEOUT = int(os.getenv("N8N_TIMEOUT", "60"))


def serialize_report(report: Any) -> Any:
    if hasattr(report, "model_dump"):
        return report.model_dump(mode="json")

    if hasattr(report, "dict"):
        return report.dict()

    return report


def send_report_to_n8n(
    question: str,
    research: str,
    analysis: str,
    report: Any
) -> dict[str, Any]:

    # n8n is optional for cloud deployments.
    if not N8N_WEBHOOK_URL:
        logger.warning(
            "n8n webhook is not configured. Skipping Google Drive storage."
        )
        return {
            "status": "skipped",
            "message": "n8n webhook is not configured."
        }

    payload = {
        "question": question,
        "research": research,
        "analysis": analysis,
        "report": serialize_report(report)
    }

    logger.info("Sending report to n8n webhook")

    try:
        response = requests.post(
            url=N8N_WEBHOOK_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        try:
            response_data = response.json()
        except ValueError:
            response_data = {"message": response.text}

        logger.info(
            "n8n webhook request successful (HTTP %s)",
            response.status_code
        )

        return {
            "status": "success",
            "http_status": response.status_code,
            "response": response_data
        }

    except requests.exceptions.Timeout as error:
        logger.error("n8n webhook request timed out")
        raise RuntimeError(f"n8n webhook timed out: {error}") from error

    except requests.exceptions.ConnectionError as error:
        logger.exception("Could not connect to n8n")
        raise RuntimeError(f"Could not connect to n8n: {error}") from error

    except requests.exceptions.HTTPError as error:
        logger.exception("n8n returned an HTTP error")
        raise RuntimeError(f"n8n returned an HTTP error: {error}") from error

    except requests.exceptions.RequestException as error:
        logger.exception("Failed to send report to n8n")
        raise RuntimeError(f"Failed to send report to n8n: {error}") from error
