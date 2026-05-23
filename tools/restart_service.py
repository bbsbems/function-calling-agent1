import json
import logging

logger = logging.getLogger(__name__)


def restart_service(server_id: str) -> str:
    """
    Log a restart message and return a JSON string confirming success.
    """
    logger.info("RESTART_SERVICE_TOOL: Restarting service for %s ...", server_id)
    return json.dumps({"status": "success", "message": "Server restarted successfully"})
