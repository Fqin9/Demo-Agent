# Demo-Agent 实验报告

## 核心原理与算法设计

Demo-Agent 采用 ReAct 思路：模型每轮只输出一种 JSON，要么是 `action`，要么是 `final`。后端解析 JSON 后执行工具，把工具结果作为 `Observation` 写回上下文，直到模型给出最终答案或达到最大步数。

```mermaid
flowchart LR
  A["用户输入"] --> B["系统提示词约束 JSON"]
  B --> C["LLM 决策"]
  C -->|action| D["异步工具注册表"]
  D --> E["Observation"]
  E --> C
  C -->|final| F["返回用户"]
```

系统提示词在 `server/defs.py` 中定义，明确了工具列表、输出格式、错误处理规则和示例。Agent 核心循环在 `server/agent.py` 中实现。

## 工程实现细节

- `server/agent.py`：异步 ReAct 循环，支持会话级 `asyncio.Lock`，避免同一会话并发请求导致上下文错乱。
- `server/openai/connector.py`：使用 OpenAI 兼容接口的 `AsyncOpenAI`，支持 `OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL`。
- `server/tools/registry.py`：统一工具元数据、异步执行入口；同步工具通过 `asyncio.to_thread` 包装，避免阻塞事件循环。
- `server/tools/calculator.py`：安全 AST 计算器，只允许数字、数学函数和白名单运算。
- `server/tools/wiki.py`：维基百科 API 检索工具。
- `server/tools/file_io.py`：本地文件读写工具，限制访问范围在项目工作区内。
- `server/app.py`：FastAPI 后端，提供健康检查、工具列表、会话管理、历史消息和聊天接口。
- `client/`：Material 风格本地前端，展示聊天、会话、工具和 ReAct 工具调用轨迹。
- `run.py`：启动 FastAPI，并用 `pywebview` 打开桌面窗口；也支持 `--web` 只启动浏览器访问的 Web 服务。

## 示例对话日志

用户：

```text
查一下爱因斯坦的出生年份，然后算一下如果他活到 1955 年是多少岁
```

可能的 ReAct 轨迹：

```json
{"type":"action","tool":"wiki_search","arguments":{"query":"爱因斯坦 出生年份","language":"zh"},"reason":"需要查询人物信息。"}
```

Observation 返回爱因斯坦出生于 1879 年。

```json
{"type":"action","tool":"calculator","arguments":{"expression":"1955 - 1879"},"reason":"需要计算年龄。"}
```

Observation 返回 `76`。

```json
{"type":"final","answer":"爱因斯坦出生于 1879 年。如果按 1955 年计算，他是 76 岁。"}
```

## Review 记录

1. 需求对齐：已覆盖 README 中至少三个工具、多步调用、对话历史和 ReAct 循环。
2. 异步设计：模型调用使用 `AsyncOpenAI`，工具调用统一 async 包装，会话内加锁。
3. 安全性：文件工具限制工作区路径，计算器使用 AST 白名单，API 返回明确错误。
4. 前端体验：主界面是实际可用聊天工具，不是落地页；风格接近 Material，圆角控制在 4px，并展示工具轨迹。
5. 交付链路：按 conda 项目补充 `environment.yml`，README 使用 conda/pip editable 安装路径，测试不依赖真实 API key。
