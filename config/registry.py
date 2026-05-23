from tools.get_server_health import get_server_health
from tools.fetch_fresh_logs import fetch_recent_logs
from tools.restart_service import restart_service
from tools.escalate import escalate_to_engineer

TOOL_REGISTRY = {
    "get_server_health": get_server_health,
    "fetch_recent_logs": fetch_recent_logs,
    "restart_service": restart_service,
    "escalate_to_engineer": escalate_to_engineer,
}