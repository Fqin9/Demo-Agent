import json
from typing import Any

from server.defs import build_system_prompt
from server.openai.connector import get_client, model
from server.tools.registry import list_tools, run_tool


class Agent:
    def __init__(self, max_steps: int = 8):
        self.max_steps = max_steps
        self.messages = [build_system_prompt(list_tools())]

    def _parse_json(self, text: str) -> dict[str, Any]:
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}")

            if start == -1 or end == -1 or end <= start:
                raise ValueError(f"LLM did not return valid JSON: {text}")

            return json.loads(text[start : end + 1])

    def _call_llm(self) -> dict[str, Any]:
        response = get_client().chat.completions.create(
            model=model,
            messages=self.messages,
            temperature=0,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("LLM returned empty content")

        self.messages.append(
            {
                "role": "assistant",
                "content": content,
            }
        )

        return self._parse_json(content)

    def run(self, user_input: str) -> str:
        self.messages.append(
            {
                "role": "user",
                "content": user_input,
            }
        )

        for _ in range(self.max_steps):
            result = self._call_llm()
            result_type = result.get("type")

            if result_type == "final":
                return str(result.get("answer", ""))

            if result_type != "action":
                return f"Error: unknown response type: {result_type}"

            tool_name = result.get("tool")
            arguments = result.get("arguments", {})

            observation = run_tool(tool_name, arguments)

            self.messages.append(
                {
                    "role": "user",
                    "content": (
                        "Observation:\n"
                        f"{observation}\n\n"
                        "请根据 observation 继续。如果任务已完成，请输出 final JSON。"
                    ),
                }
            )

        return "Error: reached max steps before finishing the task"
