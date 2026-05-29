from __future__ import annotations

import asyncio
import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import asdict, dataclass
from typing import Any

from server.defs import build_observation_message, build_system_prompt
from server.openai.connector import chat_completion_content
from server.tools.registry import list_tools, run_tool


ChatComplete = Callable[[list[dict[str, str]]], Awaitable[str]]


@dataclass(slots=True)
class AgentStep:
    index: int
    tool: str
    arguments: dict[str, Any]
    reason: str
    observation: str
    raw_response: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class AgentResult:
    answer: str
    steps: list[AgentStep]
    messages: list[dict[str, str]]
    stopped_by_limit: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "steps": [step.to_dict() for step in self.steps],
            "messages": self.messages,
            "stopped_by_limit": self.stopped_by_limit,
        }


class Agent:
    def __init__(
        self,
        *,
        max_steps: int = 8,
        max_messages: int = 32,
        temperature: float = 0,
        chat_complete: ChatComplete | None = None,
    ) -> None:
        self.max_steps = max_steps
        self.max_messages = max_messages
        self.temperature = temperature
        self._chat_complete = chat_complete
        self._lock = asyncio.Lock()
        self.messages: list[dict[str, str]] = [build_system_prompt(list_tools())]

    def reset(self) -> None:
        self.messages = [build_system_prompt(list_tools())]

    def _trim_messages(self) -> None:
        if len(self.messages) <= self.max_messages:
            return

        system_prompt = self.messages[0]
        tail = self.messages[-(self.max_messages - 1) :]
        self.messages = [system_prompt, *tail]

    def _extract_json_text(self, text: str) -> str:
        stripped = text.strip()

        code_block = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", stripped, re.DOTALL)
        if code_block:
            stripped = code_block.group(1).strip()

        if stripped.startswith("{") and stripped.endswith("}"):
            return stripped

        start = stripped.find("{")
        end = stripped.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError(f"LLM did not return valid JSON: {text}")

        return stripped[start : end + 1]

    def _parse_json(self, text: str) -> dict[str, Any]:
        parsed = json.loads(self._extract_json_text(text))
        if not isinstance(parsed, dict):
            raise ValueError("LLM JSON response must be an object")
        return parsed

    async def _call_llm(self) -> tuple[dict[str, Any], str]:
        if self._chat_complete is not None:
            content = await self._chat_complete(list(self.messages))
        else:
            content = await chat_completion_content(
                list(self.messages),
                temperature=self.temperature,
            )

        self.messages.append({"role": "assistant", "content": content})
        self._trim_messages()
        return self._parse_json(content), content

    async def run(self, user_input: str) -> AgentResult:
        if not isinstance(user_input, str) or not user_input.strip():
            raise ValueError("user_input must be a non-empty string")

        async with self._lock:
            self.messages.append({"role": "user", "content": user_input.strip()})
            self._trim_messages()
            steps: list[AgentStep] = []

            for index in range(1, self.max_steps + 1):
                result, raw_response = await self._call_llm()
                result_type = result.get("type")

                if result_type == "final":
                    answer = str(result.get("answer", "")).strip()
                    return AgentResult(
                        answer=answer,
                        steps=steps,
                        messages=list(self.messages),
                    )

                if result_type != "action":
                    raise ValueError(f"unknown response type: {result_type}")

                tool_name = str(result.get("tool") or "").strip()
                arguments = result.get("arguments", {})
                reason = str(result.get("reason") or "").strip()

                if not tool_name:
                    observation = "Error: action must include a tool name"
                else:
                    observation = await run_tool(tool_name, arguments)

                steps.append(
                    AgentStep(
                        index=index,
                        tool=tool_name,
                        arguments=arguments if isinstance(arguments, dict) else {},
                        reason=reason,
                        observation=observation,
                        raw_response=raw_response,
                    )
                )

                self.messages.append(build_observation_message(observation))
                self._trim_messages()

            answer = "任务未在最大步骤数内完成，请缩小问题范围或提高 max_steps。"
            self.messages.append(
                {
                    "role": "assistant",
                    "content": json.dumps(
                        {"type": "final", "answer": answer},
                        ensure_ascii=False,
                    ),
                }
            )
            self._trim_messages()
            return AgentResult(
                answer=answer,
                steps=steps,
                messages=list(self.messages),
                stopped_by_limit=True,
            )
