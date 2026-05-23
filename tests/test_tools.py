import json

from tools.escalate import escalate_to_engineer
from tools.fetch_fresh_logs import fetch_recent_logs
from tools.get_server_health import get_server_health
from tools.restart_service import restart_service


def test_get_server_health_returns_known_metrics():
    result = json.loads(get_server_health("payment-server-01"))

    assert result == {"cpu": "98%", "memory": "40%", "status": "Warning"}


def test_get_server_health_returns_error_for_unknown_server():
    result = json.loads(get_server_health("unknown-server"))

    assert result == {"error": "Server not found. Check the ID."}


def test_fetch_recent_logs_respects_line_count():
    result = json.loads(fetch_recent_logs("search-index-09", lines=2))

    assert result == {
        "logs": [
            "[INFO] Indexing started",
            "[ERROR] Connection refused: elastic-cluster-main:9200",
        ]
    }


def test_fetch_recent_logs_returns_default_logs_for_unknown_server():
    result = json.loads(fetch_recent_logs("unknown-server"))

    assert result == {
        "logs": ["[INFO] System stable", "[INFO] Heartbeat signal received"]
    }


def test_restart_service_returns_success_message():
    result = json.loads(restart_service("auth-service-03"))

    assert result == {
        "status": "success",
        "message": "Server restarted successfully",
    }


def test_escalate_to_engineer_returns_ticket_message():
    result = json.loads(escalate_to_engineer("Database logs need review"))

    assert result == {"message": "Ticket created with Database logs need review."}

