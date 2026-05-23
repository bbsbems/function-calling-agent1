# Function Calling Agent

A small Python project that demonstrates an OpenAI-powered operations agent using tool/function calling. The agent acts as a Level 1 IT responder: it inspects server health, fetches recent logs, restarts services when CPU or memory is too high, and escalates issues that look like dependency failures or unknown incidents.

The project uses mocked local tools, so it is useful for learning and experimenting with the function-calling control flow without connecting to real infrastructure.

## What This Project Does

The agent receives a natural-language incident report, decides which diagnostic tools to call, executes the corresponding local Python functions, sends those tool results back to the model, and repeats until the model returns a final response.

Current behavior is guided by the system prompt in `agent.py`:

- If CPU or memory usage is greater than 90%, restart the service.
- If logs show critical dependency errors such as connection refused, escalate to an engineer.
- If the server appears healthy, report that no automated action is needed.

## Project Structure

```text
.
├── agent.py
├── main.py
├── Pipfile
├── Pipfile.lock
├── config/
│   ├── loader.py
│   ├── registry.py
│   └── tools_schema.json
├── tests/
│   ├── conftest.py
│   ├── test_agent.py
│   ├── test_config.py
│   └── test_tools.py
└── tools/
    ├── escalate.py
    ├── fetch_fresh_logs.py
    ├── get_server_health.py
    └── restart_service.py
```

### Key Files

- `main.py` defines demo prompts in `SCENARIOS`, configures logging, and runs them via `main()` when executed as a script (`if __name__ == "__main__"`).
- `agent.py` contains the `OpenAIAgent` class and the function-calling loop.
- `config/tools_schema.json` defines the tools exposed to the OpenAI model.
- `config/registry.py` maps tool names from the schema to Python functions.
- `config/loader.py` loads and validates the schema once per process (`functools.lru_cache`); multiple agents share the cached result.
- `tools/` contains the local tool implementations used by the agent.
- `tests/` contains pytest coverage for the local tools, schema/registry validation, and the agent loop.

## Requirements

- Python 3.14.4, as declared in `Pipfile`
- Pipenv
- An OpenAI API key

## Setup

Install dependencies:

```bash
pipenv install
```

Install development dependencies, including pytest:

```bash
pipenv install --dev
```

Activate the virtual environment:

```bash
pipenv shell
```

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-api-key"
```

If you use `direnv`, you can place local environment exports in `.envrc`. This file is ignored by Git because it may contain machine-specific or secret values.

## Running the Demo

Run:

```bash
pipenv run python main.py
```

`main.py` iterates over five built-in prompts in `SCENARIOS`:

| Scenario | Server | Expected Agent Behavior |
| --- | --- | --- |
| High CPU | `payment-server-01` | Check health, inspect logs, restart service |
| Healthy database | `db-node-02` | Check health/logs and report healthy or no action needed |
| High memory | `auth-service-03` | Detect memory over 90%, inspect logs, restart service |
| Dependency failure | `search-index-09` | Detect connection refused/dependency failure and escalate |
| Healthy frontend | `frontend-node-04` | Confirm normal metrics and healthy logs |

`main.py` configures logging at INFO level (`logging.basicConfig`). Tool modules and the demo entrypoint use the standard `logging` package instead of `print`, so you can see which tools the model selected and each final agent response in the console.

## Running Tests

Run the test suite with:

```bash
pipenv run pytest
```

The tests cover:

- mocked tool return values and fallback behavior
- schema loading, registry consistency, and process-level schema caching
- agent initialization when `OPENAI_API_KEY` is missing
- the agent tool-calling loop using a fake OpenAI client, so tests do not call the real API

`tests/conftest.py` clears the schema cache before and after each test so isolated cases (such as missing implementations) do not leak state.

Latest verified result:

```text
13 passed in 0.16s
```

## How Tool Calling Works

1. `OpenAIAgent.run()` builds an initial conversation containing the system instructions and the user's incident prompt.
2. The OpenAI Chat Completions API receives the available tool schemas loaded from `config/tools_schema.json` via `load_tools_schema()` (cached for the lifetime of the process).
3. If the model requests one or more tool calls, the agent looks up each tool name in `TOOL_REGISTRY`.
4. The matching Python function is executed with the model-provided arguments.
5. The tool result is appended to the conversation as a tool message.
6. The loop continues until the model returns a final answer without additional tool calls.

This loop is implemented in `agent.py`.

## Available Tools

### `get_server_health`

Checks mocked CPU, memory, and status values for a server.

Input:

```json
{
  "server_id": "payment-server-01"
}
```

### `fetch_recent_logs`

Returns mocked recent log lines for a server.

Input:

```json
{
  "server_id": "payment-server-01",
  "lines": 5
}
```

### `restart_service`

Simulates a service restart and returns a success response.

Input:

```json
{
  "server_id": "payment-server-01"
}
```

### `escalate_to_engineer`

Simulates creating an escalation ticket for a human engineer.

Input:

```json
{
  "summary": "Search index cannot reach elastic-cluster-main:9200."
}
```

## Adding a New Tool

To add another tool:

1. Create a Python function in `tools/`.
2. Import it in `config/registry.py`.
3. Add it to the `TOOL_REGISTRY` dictionary.
4. Add the matching schema entry to `config/tools_schema.json`.

The function name in `tools_schema.json` must exactly match the key in `TOOL_REGISTRY`. `load_tools_schema()` validates this on first load and raises an error if the schema references a missing implementation. After you edit `tools_schema.json`, restart the Python process (or call `load_tools_schema.cache_clear()`) so the cached schema is reloaded.

## Configuration

The agent currently defaults to the `gpt-4o` model:

```python
agent = OpenAIAgent()
```

You can pass a different model when constructing the agent:

```python
agent = OpenAIAgent(model="gpt-4o-mini")
```

## Development Notes

- `Pipfile.lock` should stay committed so installs are reproducible.
- `pytest` is declared as a development dependency in `Pipfile`.
- Generated Python bytecode, local virtual environments, IDE metadata, logs, and local environment files are ignored by `.gitignore`.
- Tool responses are currently JSON strings. The agent serializes tool outputs again when adding them to the conversation, so keep return values predictable if you extend the project.
- `load_tools_schema()` is cached with `@lru_cache`; the JSON file is read at most once per process unless the cache is cleared.
- Demo and tool output use `logging` at INFO. Importing `main` or tool modules does not configure handlers; run `python main.py` or call `logging.basicConfig()` yourself to see log output.
- The tools are mocked and safe for demos; `restart_service` and `escalate_to_engineer` do not perform real infrastructure actions.

## Troubleshooting

### `OPENAI_API_KEY is not set`

Set the environment variable before running the project:

```bash
export OPENAI_API_KEY="your-api-key"
```

### `Missing implementation: <tool_name>`

The tool exists in `config/tools_schema.json`, but there is no matching key in `TOOL_REGISTRY`. Add the function to `config/registry.py` or update the schema name.

### `Tool not implemented: <tool_name>`

The model requested a tool that is not registered locally. Confirm that the schema and registry use the same function name.
