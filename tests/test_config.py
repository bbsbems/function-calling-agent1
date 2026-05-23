import json

from config.loader import load_tools_schema
from config.registry import TOOL_REGISTRY


def test_load_tools_schema_is_cached():
    first = load_tools_schema()
    second = load_tools_schema()
    assert first is second


def test_load_tools_schema_returns_registered_tool_definitions():
    schema = load_tools_schema()
    schema_names = {tool["function"]["name"] for tool in schema}

    assert schema_names == set(TOOL_REGISTRY)


def test_load_tools_schema_raises_for_missing_implementation(monkeypatch, tmp_path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    schema_file = config_dir / "tools_schema.json"
    schema_file.write_text(
        json.dumps(
            {
                "tools_schema": [
                    {
                        "type": "function",
                        "function": {
                            "name": "missing_tool",
                            "description": "A tool that does not exist.",
                            "parameters": {"type": "object", "properties": {}},
                        },
                    }
                ]
            }
        )
    )

    class FakePath:
        @staticmethod
        def resolve():
            return tmp_path / "config" / "loader.py"

    monkeypatch.setattr("config.loader.Path", lambda *_args, **_kwargs: FakePath)

    try:
        load_tools_schema()
    except ValueError as error:
        assert str(error) == "Missing implementation: missing_tool"
    else:
        raise AssertionError("Expected missing tool implementation to raise ValueError")
