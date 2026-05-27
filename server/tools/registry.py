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
            "expression": "A mathematical expression, for example: 1 + 2 * sqrt(9)",
        },
    ),
    "read_file": Tool(
        name="read_file",
        func=read_file,
        description="Read a text file from the project workspace.",
        parameters={
            "file_path": "Path of the file to read, relative to the project root.",
        },
    ),
    "write_file": Tool(
        name="write_file",
        func=write_file,
        description="Write text content to a file in the project workspace.",
        parameters={
            "file_path": "Path of the file to write, relative to the project root.",
            "content": "Text content to write into the file.",
            "append": "Optional boolean. If true, append content instead of overwriting.",
        },
    ),
    "wiki_search": Tool(
        name="wiki_search",
        func=wiki_search,
        description="Search Wikipedia or a wiki-like knowledge source.",
        parameters={
            "query": "The keyword or question to search.",
        },
    ),
}


def list_tools() -> list[dict[str, Any]]:
    """Return tool metadata for prompt construction or debugging."""
    return [
        {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        }
        for tool in TOOLS.values()
    ]


def get_tool(tool_name: str) -> Tool:
    """Get a registered tool by name."""
    if not isinstance(tool_name, str) or not tool_name.strip():
        raise ValueError("tool_name must be a non-empty string")

    normalized_name = tool_name.strip()

    if normalized_name not in TOOLS:
        available = ", ".join(sorted(TOOLS))
        raise ValueError(
            f"Unknown tool: {normalized_name}. Available tools: {available}"
        )

    return TOOLS[normalized_name]


def run_tool(tool_name: str, arguments: dict[str, Any] | None = None, **kwargs: Any) -> str:
    """Run a registered tool by name.

    Supports both styles:

    run_tool("calculator", {"expression": "1 + 2"})
    run_tool("calculator", expression="1 + 2")
    """
    try:
        tool = get_tool(tool_name)

        if arguments is None:
            arguments = {}

        if not isinstance(arguments, dict):
            return "Error: tool arguments must be a dictionary"

        final_arguments = {**arguments, **kwargs}
        result = tool.func(**final_arguments)

        if result is None:
            return ""

        return str(result)

    except TypeError as exc:
        return f"Error: invalid arguments for tool '{tool_name}': {exc}"
    except Exception as exc:
        return f"Error: {exc}"


def run_tool_from_action(action: dict[str, Any]) -> str:
    """Run a tool from a parsed action dictionary.

    Expected format:
    {
        "tool": "calculator",
        "arguments": {
            "expression": "1 + 2"
        }
    }
    """
    if not isinstance(action, dict):
        return "Error: action must be a dictionary"

    tool_name = action.get("tool") or action.get("name")
    arguments = action.get("arguments") or action.get("args") or {}

    if not tool_name:
        return "Error: action must include a tool name"

    return run_tool(tool_name, arguments)