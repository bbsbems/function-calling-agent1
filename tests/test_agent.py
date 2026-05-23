import json
from types import SimpleNamespace

import pytest

import agent as agent_module
from agent import OpenAIAgent


class FakeChatCompletions:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        message = self.responses.pop(0)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    def __init__(self, responses):
        self.chat = SimpleNamespace(completions=FakeChatCompletions(responses))


def make_agent(fake_client, tools=None):
    test_agent = OpenAIAgent.__new__(OpenAIAgent)
    test_agent.client = fake_client
    test_agent.model = "test-model"
    test_agent.tools = tools or []
    return test_agent


def test_init_requires_openai_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="OPENAI_API_KEY is not set"):
        OpenAIAgent()


def test_run_returns_final_message_without_tool_calls():
    final_message = SimpleNamespace(content="Server looks healthy.", tool_calls=None)
    fake_client = FakeClient([final_message])
    test_agent = make_agent(fake_client, tools=[{"type": "function"}])

    result = test_agent.run("Check frontend-node-04")

    assert result == "Server looks healthy."
    call = fake_client.chat.completions.calls[0]
    assert call["model"] == "test-model"
    assert call["tools"] == [{"type": "function"}]
    assert call["messages"][0]["role"] == "system"
    assert call["messages"][1] == {
        "role": "user",
        "content": "Check frontend-node-04",
    }


def test_run_executes_tool_calls_until_final_response(monkeypatch):
    tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="fake_tool",
            arguments=json.dumps({"server_id": "payment-server-01"}),
        ),
    )
    tool_message = SimpleNamespace(content=None, tool_calls=[tool_call])
    final_message = SimpleNamespace(content="Restart completed.", tool_calls=None)
    fake_client = FakeClient([tool_message, final_message])
    test_agent = make_agent(fake_client)

    def fake_tool(server_id):
        return {"server_id": server_id, "status": "ok"}

    monkeypatch.setitem(agent_module.TOOL_REGISTRY, "fake_tool", fake_tool)

    result = test_agent.run("The payment server is slow")

    assert result == "Restart completed."
    second_call_messages = fake_client.chat.completions.calls[1]["messages"]
    assert second_call_messages[-1] == {
        "role": "tool",
        "tool_call_id": "call_123",
        "content": json.dumps({"server_id": "payment-server-01", "status": "ok"}),
    }


def test_run_raises_for_unregistered_tool():
    tool_call = SimpleNamespace(
        id="call_456",
        function=SimpleNamespace(name="unknown_tool", arguments=json.dumps({})),
    )
    tool_message = SimpleNamespace(content=None, tool_calls=[tool_call])
    test_agent = make_agent(FakeClient([tool_message]))

    with pytest.raises(ValueError, match="Tool not implemented: unknown_tool"):
        test_agent.run("Please use a missing tool")

