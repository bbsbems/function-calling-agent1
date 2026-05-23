import os
import json
from openai import OpenAI

from config.loader import load_tools_schema
from config.registry import TOOL_REGISTRY


class OpenAIAgent:
    def __init__(self, model: str = "gpt-4o"):
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set")

        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.tools = load_tools_schema()

    def run(self, prompt: str):
        messages = [
            {"role": "system", "content": "You are a Level 1 IT Responder. Investigate server issues. "
                                          "If CPU or Memory is > 90%, restart the service. If logs show critical dependency errors (like connection refused) that a restart won't fix, escalate to an engineer."},
            {"role": "user", "content": prompt}
        ]

        while True:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools
            )

            message = response.choices[0].message

            # ✅ final response
            if not message.tool_calls:
                return message.content

            messages.append(message)

            # ✅ execute tool calls
            for tool_call in message.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)

                if name not in TOOL_REGISTRY:
                    raise ValueError(f"Tool not implemented: {name}")

                result = TOOL_REGISTRY[name](**args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })