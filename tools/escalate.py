import json
import logging

logger = logging.getLogger(__name__)


def escalate_to_engineer(summary: str) -> str:
    """Log escalation and return a JSON string confirming the ticket was created."""
    logger.info("TOOL_ESCALATE: Escalating to human...")
    return json.dumps({"message": f"Ticket created with {summary}."})