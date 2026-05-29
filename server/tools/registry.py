from __future__ import annotations

import asyncio
import inspect
from dataclasses import dataclass
from typing import Any, Callable

from server.tools.calculator import calculate
from server.tools.file_io import read_file, write_file
from server.tools.wiki import wiki_search


@dataclass(frozen=True)
class Tool:
    name: str
    func: Callable[..., Any]
    description: str
    parameters: dict[str, str]


TOOLS: dict[str, Tool] = {
    "calculator": Tool(
        name="calculator",
        func=calculate,
        description="Evaluate a safe mathematical expression.",
        parameters={
            "expression": "A mathematical expression, for example: 1 + 2 * sqrt(9).",
        },
    ),
    "wiki_search": Tool(
        name="wiki_search",
        func=wiki_search,
        description="Search Wikipedia and return concise encyclopedic results.",
        parameters={
            "query": "The keyword or question to search.",
            "language": "Optional language code, for example: zh or en.",
            "limit": "Optional result count from 1 to 5.",
            "sentences": "Optional summary sentence count from 1 to 5.",
        },
    ),
    "read_file": Tool(
        name="read_file",
        func=read_file,
        description="Read a text file from the project workspace.",
        parameters={
            "file_path": "Path of the file to read, relative to the project root.",
            "encoding": "Optional text encoding, default utf-8.",
        },
    ),
    "write_file": Tool(
        name="write_file",
        func=write_file,
        description="Write text content to a file in the project workspace.",
        parameters={
            "file_path": "Path of the file to write, relative to the project root.",
            "content": "Text content to write into the file.",
            "append": "Optional boolean. If true, append instead of overwrite.",
            "encoding": "Optional text encoding, default utf-8.",
        },
    ),
}


def list_tools() -> list[dict[str, Any]]:
    return [
        {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        }
        for tool in TOOLS.values()
    ]


def get_tool(tool_name: str) -> Tool:
    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ValueError("tool_name must be a non-empty string")

    normalized_name = tool_name.strip()
    if normalized_name not in TOOLS:
        available = ", ".join(sorted(TOOLS))
        raise ValueError(f"Unknown tool: {normalized_name}. Available tools: {available}")

    return TOOLS[normalized_name]


async def _call_tool(tool: Tool, arguments: dict[str, Any]) -> Any:
    if inspect.iscoroutinefunction(tool.func):
        return await tool.func(**arguments)

    result = await asyncio.to_thread(tool.func, **arguments)
    if inspect.isawaitable(result):
        return await result
    return result


async def run_tool(
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    **kwargs: Any,
) -> str:
    try:
        tool = get_tool(tool_name)

        if arguments is None:
            arguments = {}

        if not isinstance(arguments, dict):
            return "Error: tool arguments must be a dictionary"

        final_arguments = {**arguments, **kwargs}
        result = await _call_tool(tool, final_arguments)

        if result is None:
            return ""

        return str(result)

    except TypeError as exc:
        return f"Error: invalid arguments for tool '{tool_name}': {exc}"
    except Exception as exc:
        return f"Error: {exc}"


async def run_tool_from_action(action: dict[str, Any]) -> str:
    if not isinstance(action, dict):
        return "Error: action must be a dictionary"

    tool_name = action.get("tool") or action.get("name")
    arguments = action.get("arguments") or action.get("args") or {}

    if not tool_name:
        return "Error: action must include a tool name"

    return await run_tool(tool_name, arguments)
