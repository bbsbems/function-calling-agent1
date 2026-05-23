import json
from functools import lru_cache
from pathlib import Path
from .registry import TOOL_REGISTRY


@lru_cache(maxsize=1)
def load_tools_schema():
    path = Path(__file__).resolve().parents[1] / "config/tools_schema.json"

    with open(path, "r") as f:
        tools_schema = json.load(f)["tools_schema"]

    for tool in tools_schema:
        name = tool["function"]["name"]
        if name not in TOOL_REGISTRY:
            raise ValueError(f"Missing implementation: {name}")

    return tools_schema