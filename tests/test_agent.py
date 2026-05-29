import asyncio
import json
import unittest

from server.agent import Agent


class AgentTests(unittest.TestCase):
    def test_multistep_tool_loop(self):
        responses = iter(
            [
                json.dumps(
                    {
                        "type": "action",
                        "tool": "calculator",
                        "arguments": {"expression": "12 * (8 + 3)"},
                        "reason": "需要计算。",
                    },
                    ensure_ascii=False,
                ),
                json.dumps(
                    {
                        "type": "final",
                        "answer": "计算结果是 132。",
                    },
                    ensure_ascii=False,
                ),
            ]
        )

        async def fake_chat(_messages):
            return next(responses)

        agent = Agent(chat_complete=fake_chat)
        result = asyncio.run(agent.run("计算 12 * (8 + 3)"))

        self.assertEqual(result.answer, "计算结果是 132。")
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.steps[0].tool, "calculator")
        self.assertEqual(result.steps[0].observation, "132")

    def test_extracts_json_from_markdown_block(self):
        async def fake_chat(_messages):
            return '```json\n{"type":"final","answer":"ok"}\n```'

        agent = Agent(chat_complete=fake_chat)
        result = asyncio.run(agent.run("hello"))

        self.assertEqual(result.answer, "ok")

    def test_stops_at_step_limit(self):
        async def fake_chat(_messages):
            return json.dumps(
                {
                    "type": "action",
                    "tool": "calculator",
                    "arguments": {"expression": "1 + 1"},
                    "reason": "需要计算。",
                },
                ensure_ascii=False,
            )

        agent = Agent(max_steps=1, chat_complete=fake_chat)
        result = asyncio.run(agent.run("一直调用工具"))

        self.assertTrue(result.stopped_by_limit)
        self.assertEqual(len(result.steps), 1)


if __name__ == "__main__":
    unittest.main()
