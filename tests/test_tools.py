import asyncio
import tempfile
import unittest
from pathlib import Path

from server.tools.calculator import calculate
from server.tools.file_io import read_file, write_file
from server.tools.registry import run_tool


class ToolTests(unittest.TestCase):
    def test_calculator_supports_safe_math(self):
        self.assertEqual(calculate("sqrt(9) + 2 ** 3"), "11.0")
        self.assertTrue(calculate("__import__('os')").startswith("Error:"))
        self.assertIn("power exponent is too large", calculate("2 ** 1000"))

    def test_file_io_roundtrip_inside_workspace(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp_dir:
            path = Path(temp_dir) / "note.txt"
            relative = path.relative_to(Path.cwd())

            written = write_file(str(relative), "hello")
            content = read_file(str(relative))

        self.assertTrue(written.startswith("Success:"))
        self.assertEqual(content, "hello")

    def test_file_io_blocks_outside_workspace(self):
        result = read_file("../outside.txt")
        self.assertIn("access outside the project workspace", result)

    def test_async_registry_wraps_sync_tools(self):
        result = asyncio.run(run_tool("calculator", {"expression": "40 + 2"}))
        self.assertEqual(result, "42")


if __name__ == "__main__":
    unittest.main()
