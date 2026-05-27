"""Built-in tools for the demo agent"""


from server.tools.calculator import calculate
from server.tools.file_io import read_file, write_file
from server.tools.wiki import wiki_search
from server.tools.registry import run_tool

__all__ = [
    "calculate",
    "read_file",
    "write_file",
    "wiki_search",
    "run_tool",
]


