# Demo-Agent 后端代码逐行讲解（零基础版）

这份文档面向零基础读者，解释项目里的后端运行代码。范围包括：

- `main.py`
- `run.py`
- `server/` 目录下所有 Python 代码

阅读小提示：

- “模块”可以先理解成一个 `.py` 文件。
- “函数”可以先理解成一段可重复使用的小程序。
- “类”可以先理解成一种自定义的数据/对象模板。
- 空行本身不执行任何逻辑，只是让代码更好读；文中会用“空行”说明。

## 1. `main.py`

这个文件非常短，是项目的最外层启动入口。

第 1 行：`from run import main`

解释：从 `run.py` 这个文件里导入一个叫 `main` 的函数。这里的 `main` 就是实际负责启动程序的函数。

第 2-3 行：空行。

解释：只是为了让导入语句和下面的启动判断分开，看起来更清楚。

第 4 行：`if __name__ == "__main__":`

解释：这是 Python 常见写法。意思是：如果这个文件是被直接运行的，比如执行 `python main.py`，就进入下面的代码。如果它只是被别的文件导入，就不自动执行下面的代码。

第 5 行：`    main()`

解释：调用第 1 行导入的 `main` 函数，真正开始启动整个项目。

## 2. `run.py`

这个文件负责启动后端服务，也可以启动一个桌面窗口。

第 1 行：`from __future__ import annotations`

解释：开启 Python 的一个未来特性，让类型标注的解析更灵活。对小白来说，可以理解成“让类型提示写起来更方便”。

第 2 行：空行。

解释：分隔导入语句。

第 3 行：`import argparse`

解释：导入 Python 标准库里的命令行参数解析工具。它可以处理 `--web`、`--port 8000` 这种启动参数。

第 4 行：`import socket`

解释：导入网络相关工具。这里用它来寻找一个当前空闲的端口。

第 5 行：`import sys`

解释：导入和 Python 解释器交互的工具。这里主要用 `sys.exit(0)` 正常退出程序。

第 6 行：`import threading`

解释：导入线程工具。这里用一个后台线程启动 FastAPI 服务。

第 7 行：`import time`

解释：导入时间工具。这里用来等待服务启动、做超时判断。

第 8 行：`import urllib.request`

解释：导入标准库的 HTTP 请求工具。这里用来访问 `/api/health`，确认服务器是否已经准备好。

第 9-10 行：空行。

解释：分隔导入部分和函数定义部分。

第 11 行：`def _free_port() -> int:`

解释：定义一个函数，名字是 `_free_port`，作用是找一个空闲端口。`-> int` 表示这个函数返回整数。

第 12 行：`    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:`

解释：创建一个网络 socket。`AF_INET` 表示 IPv4，`SOCK_STREAM` 表示 TCP。`with` 会在用完后自动关闭 socket。

第 13 行：`        sock.bind(("127.0.0.1", 0))`

解释：把 socket 绑定到本机地址 `127.0.0.1`，端口写 `0` 表示让系统自动分配一个空闲端口。

第 14 行：`        return int(sock.getsockname()[1])`

解释：`getsockname()` 会返回绑定后的地址和端口，例如 `("127.0.0.1", 52341)`；`[1]` 取端口，再转换成整数返回。

第 15-16 行：空行。

解释：分隔两个函数。

第 17 行：`def _wait_until_ready(url: str, timeout: float = 20) -> None:`

解释：定义一个函数，用来等待服务器启动完成。`url` 是服务器地址，`timeout` 是最多等待多少秒，默认 20 秒。`-> None` 表示没有返回值。

第 18 行：`    deadline = time.time() + timeout`

解释：计算截止时间。`time.time()` 是当前时间戳，加上 `timeout` 后就是最多等到什么时候。

第 19 行：`    last_error: Exception | None = None`

解释：准备一个变量记录最后一次请求失败的错误。它可以是异常对象，也可以是 `None`。

第 20 行：空行。

解释：分隔准备变量和循环逻辑。

第 21 行：`    while time.time() < deadline:`

解释：只要当前时间还没超过截止时间，就不断尝试检查服务是否可用。

第 22 行：`        try:`

解释：开始一段“尝试执行”的代码。如果里面出错，会跳到 `except` 处理。

第 23 行：`            with urllib.request.urlopen(f"{url}/api/health", timeout=1) as response:`

解释：访问服务器的健康检查接口 `/api/health`。`timeout=1` 表示单次请求最多等 1 秒。

第 24 行：`                if response.status == 200:`

解释：判断 HTTP 状态码是否是 200。200 通常表示请求成功。

第 25 行：`                    return`

解释：如果健康检查成功，直接结束这个函数，表示服务器已经准备好了。

第 26 行：`        except Exception as exc:  # noqa: BLE001 - startup polling should be forgiving`

解释：如果请求失败，不让程序立刻崩溃，而是捕获错误。注释里的 `noqa` 是给代码检查工具看的，说明这里故意捕获所有异常。

第 27 行：`            last_error = exc`

解释：把这次失败的错误保存起来，方便最后超时时告诉用户原因。

第 28 行：`        time.sleep(0.2)`

解释：暂停 0.2 秒再试，避免疯狂请求。

第 29 行：空行。

解释：分隔循环和超时后的处理。

第 30 行：`    raise RuntimeError(f"Server did not become ready: {last_error}")`

解释：如果一直等到超时还没成功，就抛出运行时错误，提示服务器没有准备好。

第 31-32 行：空行。

解释：分隔两个函数。

第 33 行：`def _run_server(host: str, port: int) -> None:`

解释：定义启动服务器的函数。`host` 是地址，`port` 是端口。

第 34 行：`    import uvicorn`

解释：导入 `uvicorn`。它是运行 FastAPI 应用的服务器。

第 35 行：空行。

解释：分隔导入和实际启动代码。

第 36 行：`    uvicorn.run(`

解释：调用 `uvicorn.run` 启动 Web 服务。下面几行都是传给它的参数。

第 37 行：`        "server.app:app",`

解释：告诉 uvicorn 要运行 `server/app.py` 里的 `app` 对象。

第 38 行：`        host=host,`

解释：设置监听地址，例如 `127.0.0.1`。

第 39 行：`        port=port,`

解释：设置监听端口，例如 `8000`。

第 40 行：`        log_level="info",`

解释：设置日志级别为 `info`，会输出一般运行信息。

第 41 行：`        reload=False,`

解释：关闭自动重载。代码变动后不会自动重启服务器。

第 42 行：`    )`

解释：结束 `uvicorn.run(...)` 的函数调用。

第 43-44 行：空行。

解释：分隔两个函数。

第 45 行：`def main() -> None:`

解释：定义主函数。这个函数负责解析启动参数，并决定用哪种方式启动项目。

第 46 行：`    parser = argparse.ArgumentParser(description="Start Demo-Agent.")`

解释：创建命令行参数解析器，并给它一段说明文字。

第 47 行：`    parser.add_argument("--host", default="127.0.0.1")`

解释：添加 `--host` 参数。默认值是本机地址 `127.0.0.1`。

第 48 行：`    parser.add_argument("--port", type=int, default=0)`

解释：添加 `--port` 参数。`type=int` 表示端口必须是整数；默认 `0` 表示自动找空闲端口。

第 49 行：`    parser.add_argument(`

解释：开始添加一个多行参数配置。

第 50 行：`        "--web",`

解释：定义一个名为 `--web` 的命令行开关。

第 51 行：`        action="store_true",`

解释：表示只要命令中出现 `--web`，这个参数值就是 `True`；没出现就是 `False`。

第 52 行：`        help="Run only the local web server without opening a desktop window.",`

解释：给 `--web` 写帮助说明，告诉用户它只启动 Web 服务，不打开桌面窗口。

第 53 行：`    )`

解释：结束 `add_argument(...)` 调用。

第 54 行：`    args = parser.parse_args()`

解释：真正读取命令行参数，把结果放进 `args`。

第 55 行：空行。

解释：分隔参数解析和启动逻辑。

第 56 行：`    port = args.port or _free_port()`

解释：如果用户传了端口，就用用户传的；如果没传或是 `0`，就调用 `_free_port()` 找一个空闲端口。

第 57 行：`    url = f"http://{args.host}:{port}"`

解释：拼出服务地址，比如 `http://127.0.0.1:8000`。

第 58 行：空行。

解释：分隔变量准备和判断逻辑。

第 59 行：`    if args.web:`

解释：判断用户是否传了 `--web`。

第 60 行：`        _run_server(args.host, port)`

解释：如果是 Web 模式，直接启动服务器。

第 61 行：`        return`

解释：Web 模式启动后就结束主函数，不继续打开桌面窗口。

第 62 行：空行。

解释：分隔 Web 模式和桌面模式。

第 63 行：`    thread = threading.Thread(`

解释：创建一个新线程。桌面模式下，服务器要在后台运行，前台还要打开窗口。

第 64 行：`        target=_run_server,`

解释：指定这个线程要执行 `_run_server` 函数。

第 65 行：`        args=(args.host, port),`

解释：给 `_run_server` 传入地址和端口。

第 66 行：`        daemon=True,`

解释：设置为守护线程。主程序退出时，这个后台线程也会跟着退出。

第 67 行：`        name="demo-agent-api",`

解释：给线程起名字，方便调试时识别。

第 68 行：`    )`

解释：结束创建线程的函数调用。

第 69 行：`    thread.start()`

解释：启动后台线程，也就是开始运行 FastAPI 服务。

第 70 行：`    _wait_until_ready(url)`

解释：等待服务器真的启动成功，再打开窗口。

第 71 行：空行。

解释：分隔服务器启动和桌面窗口逻辑。

第 72 行：`    try:`

解释：尝试导入桌面窗口库。

第 73 行：`        import webview`

解释：导入 `pywebview` 的模块，用来打开本地桌面窗口。

第 74 行：`    except ImportError:`

解释：如果没有安装 `webview`，会进入这里。

第 75 行：`        print("pywebview is not installed. The web UI is available at:", url)`

解释：在命令行打印提示，告诉用户没装桌面窗口库，但 Web 页面仍可以通过 URL 打开。

第 76 行：`        thread.join()`

解释：等待服务器线程一直运行，避免程序直接退出。

第 77 行：`        return`

解释：没有桌面窗口库时，到这里就结束主函数。

第 78 行：空行。

解释：分隔异常处理和正常打开窗口逻辑。

第 79 行：`    webview.create_window(`

解释：创建一个桌面窗口。窗口里面加载的是本地 Web 页面。

第 80 行：`        "Demo Agent",`

解释：设置窗口标题为 `Demo Agent`。

第 81 行：`        url,`

解释：让窗口打开刚才启动的本地服务地址。

第 82 行：`        width=1180,`

解释：设置窗口宽度为 1180 像素。

第 83 行：`        height=760,`

解释：设置窗口高度为 760 像素。

第 84 行：`        min_size=(980, 640),`

解释：设置窗口最小尺寸，宽不能小于 980，高不能小于 640。

第 85 行：`        text_select=True,`

解释：允许用户在窗口里选中文本。

第 86 行：`    )`

解释：结束创建窗口的函数调用。

第 87 行：`    webview.start()`

解释：真正启动桌面窗口事件循环，让窗口显示并开始响应操作。

第 88-89 行：空行。

解释：分隔主函数和直接运行判断。

第 90 行：`if __name__ == "__main__":`

解释：判断这个文件是不是被直接运行。

第 91 行：`    try:`

解释：尝试执行主函数，方便捕获键盘中断。

第 92 行：`        main()`

解释：调用主函数，启动项目。

第 93 行：`    except KeyboardInterrupt:`

解释：如果用户按 `Ctrl+C` 中断程序，就进入这里。

第 94 行：`        sys.exit(0)`

解释：以正常状态码 `0` 退出程序。

## 3. `server/__init__.py`

这个文件让 `server` 目录成为一个 Python 包。

第 1 行：`"""Demo-Agent backend package."""`

解释：这是模块文档字符串，用一句话说明 `server` 包是 Demo-Agent 的后端包。

## 4. `server/app.py`

这个文件是 FastAPI 后端入口，定义 HTTP 接口和会话管理。

第 1 行：`from __future__ import annotations`

解释：开启更灵活的类型标注写法。

第 2 行：空行。

解释：分隔导入语句。

第 3 行：`import asyncio`

解释：导入异步编程库。这里用它的 `Lock` 来保护会话数据。

第 4 行：`import uuid`

解释：导入 UUID 工具。这里用它生成唯一的会话 ID。

第 5 行：`from dataclasses import dataclass`

解释：导入 `dataclass` 装饰器，可以更方便地定义只存数据的类。

第 6 行：`from datetime import UTC, datetime`

解释：导入时间相关工具。`datetime` 表示日期时间，`UTC` 表示 UTC 时区。

第 7 行：`from pathlib import Path`

解释：导入路径工具。它比普通字符串更适合处理文件夹和文件路径。

第 8 行：`from typing import Any`

解释：导入 `Any` 类型，表示“任意类型”。

第 9 行：空行。

解释：分隔标准库导入和第三方库导入。

第 10 行：`from fastapi import FastAPI, HTTPException`

解释：导入 FastAPI 主类和 HTTP 异常类。`FastAPI` 用来创建 Web 应用，`HTTPException` 用来返回错误状态码。

第 11 行：`from fastapi.middleware.cors import CORSMiddleware`

解释：导入跨域中间件。它控制浏览器是否允许别的网站访问这个后端。

第 12 行：`from fastapi.staticfiles import StaticFiles`

解释：导入静态文件服务工具。它可以把 `client/` 里的 HTML/CSS/JS 作为网页返回。

第 13 行：`from pydantic import BaseModel, Field`

解释：导入 Pydantic 的模型工具。它可以校验请求和响应数据格式。

第 14 行：空行。

解释：分隔第三方库和项目内部代码。

第 15 行：`from server.agent import Agent`

解释：从 `server/agent.py` 导入核心 Agent 类。

第 16 行：`from server.tools.registry import list_tools`

解释：从工具注册表导入 `list_tools`，用于返回当前可用工具列表。

第 17-18 行：空行。

解释：分隔导入和常量定义。

第 19 行：`ROOT_DIR = Path(__file__).resolve().parents[1]`

解释：计算项目根目录。`__file__` 是当前文件路径，`resolve()` 转成绝对路径，`parents[1]` 往上两级到项目根目录。

第 20 行：`CLIENT_DIR = ROOT_DIR / "client"`

解释：得到前端目录路径，也就是项目根目录下的 `client` 文件夹。

第 21-22 行：空行。

解释：分隔路径常量和请求模型。

第 23 行：`class SessionCreateRequest(BaseModel):`

解释：定义创建会话时请求体的数据格式。它继承 `BaseModel`，表示这是一个 Pydantic 模型。

第 24 行：`    title: str | None = Field(default=None, max_length=80)`

解释：请求里可以带 `title`，类型是字符串或空值。默认是 `None`，最长 80 个字符。

第 25-26 行：空行。

解释：分隔不同的数据模型。

第 27 行：`class SessionInfo(BaseModel):`

解释：定义返回给前端的会话信息格式。

第 28 行：`    session_id: str`

解释：会话 ID，是字符串。

第 29 行：`    title: str`

解释：会话标题，是字符串。

第 30 行：`    created_at: str`

解释：会话创建时间，返回时用字符串表示。

第 31 行：`    updated_at: str`

解释：会话最近更新时间，返回时用字符串表示。

第 32 行：`    message_count: int`

解释：会话里的消息数量，是整数。

第 33-34 行：空行。

解释：分隔数据模型。

第 35 行：`class ChatMessageResponse(BaseModel):`

解释：定义单条聊天消息返回给前端时的格式。

第 36 行：`    role: str`

解释：消息角色，比如 `user` 或 `assistant`。

第 37 行：`    content: str`

解释：消息内容。

第 38-39 行：空行。

解释：分隔数据模型。

第 40 行：`class ChatRequest(BaseModel):`

解释：定义 `/api/chat` 接口收到的请求体格式。

第 41 行：`    message: str = Field(min_length=1)`

解释：用户消息必须是字符串，并且长度至少为 1。

第 42 行：`    session_id: str | None = None`

解释：请求可以带会话 ID；如果不带，就创建新会话。

第 43-44 行：空行。

解释：分隔数据模型。

第 45 行：`class ToolStepResponse(BaseModel):`

解释：定义一次工具调用轨迹的返回格式。

第 46 行：`    index: int`

解释：工具调用是第几步。

第 47 行：`    tool: str`

解释：工具名称。

第 48 行：`    arguments: dict[str, Any]`

解释：工具参数，是一个字典；键是字符串，值可以是任意类型。

第 49 行：`    reason: str`

解释：模型选择调用这个工具的简短理由。

第 50 行：`    observation: str`

解释：工具执行后的结果。

第 51 行：`    raw_response: str`

解释：模型原始返回内容，通常是一段 JSON 字符串。

第 52-53 行：空行。

解释：分隔数据模型。

第 54 行：`class ChatResponse(BaseModel):`

解释：定义 `/api/chat` 接口最终返回给前端的数据格式。

第 55 行：`    session_id: str`

解释：这次聊天所属的会话 ID。

第 56 行：`    answer: str`

解释：Agent 给用户的最终回答。

第 57 行：`    steps: list[ToolStepResponse]`

解释：工具调用步骤列表，每个元素都符合 `ToolStepResponse` 格式。

第 58 行：`    stopped_by_limit: bool`

解释：布尔值，表示是否因为达到最大步骤数而停止。

第 59-60 行：空行。

解释：分隔数据模型。

第 61 行：`class HealthResponse(BaseModel):`

解释：定义健康检查接口返回的数据格式。

第 62 行：`    status: str`

解释：服务状态，比如 `ok`。

第 63 行：`    tools: int`

解释：当前注册了多少个工具。

第 64-65 行：空行。

解释：分隔数据模型和普通数据类。

第 66 行：`@dataclass(slots=True)`

解释：把下面的类变成数据类。`slots=True` 可以减少内存占用，并限制对象只能有声明过的字段。

第 67 行：`class ChatSession:`

解释：定义后端内部使用的会话对象。

第 68 行：`    session_id: str`

解释：会话 ID。

第 69 行：`    title: str`

解释：会话标题。

第 70 行：`    agent: Agent`

解释：每个会话都有自己的 Agent 实例，用来保存上下文。

第 71 行：`    created_at: datetime`

解释：会话创建时间。

第 72 行：`    updated_at: datetime`

解释：会话最后更新时间。

第 73 行：`    history: list[dict[str, str]]`

解释：历史消息列表。每条消息是一个字典，比如 `{"role": "user", "content": "你好"}`。

第 74 行：空行。

解释：分隔字段和方法。

第 75 行：`    def to_info(self) -> SessionInfo:`

解释：定义一个方法，把内部会话对象转换成可以返回给前端的 `SessionInfo`。

第 76 行：`        return SessionInfo(`

解释：开始创建一个 `SessionInfo` 对象并返回。

第 77 行：`            session_id=self.session_id,`

解释：把当前会话的 ID 填进返回对象。

第 78 行：`            title=self.title,`

解释：把当前会话标题填进返回对象。

第 79 行：`            created_at=self.created_at.isoformat(),`

解释：把创建时间转换成 ISO 格式字符串，例如 `2026-05-28T12:00:00+00:00`。

第 80 行：`            updated_at=self.updated_at.isoformat(),`

解释：把更新时间也转换成字符串。

第 81 行：`            message_count=len(self.history),`

解释：用 `len` 计算历史消息数量。

第 82 行：`        )`

解释：结束 `SessionInfo(...)` 的创建。

第 83-84 行：空行。

解释：分隔类定义和 FastAPI 应用创建。

第 85 行：`app = FastAPI(title="Demo-Agent", version="0.1.0")`

解释：创建 FastAPI 应用对象。标题是 `Demo-Agent`，版本是 `0.1.0`。

第 86 行：`app.add_middleware(`

解释：给 FastAPI 应用添加中间件。中间件可以理解成请求进入接口前后经过的一层处理。

第 87 行：`    CORSMiddleware,`

解释：指定添加的是 CORS 跨域中间件。

第 88 行：`    allow_origins=["*"],`

解释：允许任何来源的网站访问这个后端。开发时方便，正式环境通常要收紧。

第 89 行：`    allow_credentials=False,`

解释：不允许跨域请求携带凭证，比如 Cookie。

第 90 行：`    allow_methods=["*"],`

解释：允许所有 HTTP 方法，比如 GET、POST、DELETE。

第 91 行：`    allow_headers=["*"],`

解释：允许所有请求头。

第 92 行：`)`

解释：结束添加中间件。

第 93 行：空行。

解释：分隔应用配置和内存数据。

第 94 行：`_sessions: dict[str, ChatSession] = {}`

解释：创建一个字典保存所有会话。键是会话 ID，值是 `ChatSession` 对象。

第 95 行：`_session_lock = asyncio.Lock()`

解释：创建异步锁，用来避免多个请求同时修改会话字典造成混乱。

第 96-97 行：空行。

解释：分隔全局变量和工具函数。

第 98 行：`def _now() -> datetime:`

解释：定义一个函数，返回当前时间。

第 99 行：`    return datetime.now(UTC)`

解释：返回当前 UTC 时间。

第 100-101 行：空行。

解释：分隔工具函数。

第 102 行：`def _default_title(message: str | None = None) -> str:`

解释：定义生成默认会话标题的函数。可以传一条用户消息，也可以不传。

第 103 行：`    if not message:`

解释：如果没有消息，或者消息是空字符串，就进入下面逻辑。

第 104 行：`        return "新会话"`

解释：没有消息时，默认标题就是“新会话”。

第 105 行：`    compact = " ".join(message.split())`

解释：把消息里的多余空白去掉。`split()` 会按空白切开，`" ".join(...)` 再用单个空格拼回去。

第 106 行：`    return compact[:28] or "新会话"`

解释：取消息前 28 个字符作为标题。如果结果还是空，就用“新会话”。

第 107-108 行：空行。

解释：分隔工具函数。

第 109 行：`async def _create_session(title: str | None = None) -> ChatSession:`

解释：定义异步函数，用来创建新会话。它返回 `ChatSession`。

第 110 行：`    async with _session_lock:`

解释：进入异步锁保护区域，保证同一时间只有一个地方创建/修改会话字典。

第 111 行：`        session_id = uuid.uuid4().hex`

解释：生成一个唯一 ID，并取它的十六进制字符串形式。

第 112 行：`        created_at = _now()`

解释：记录当前时间，作为创建时间。

第 113 行：`        session = ChatSession(`

解释：开始创建一个新的 `ChatSession` 对象。

第 114 行：`            session_id=session_id,`

解释：设置会话 ID。

第 115 行：`            title=title or "新会话",`

解释：如果传了标题就用传入标题，否则用“新会话”。

第 116 行：`            agent=Agent(),`

解释：给这个会话创建一个新的 Agent。这样每个会话都有独立上下文。

第 117 行：`            created_at=created_at,`

解释：设置创建时间。

第 118 行：`            updated_at=created_at,`

解释：刚创建时，更新时间和创建时间一样。

第 119 行：`            history=[],`

解释：新会话一开始没有历史消息，所以是空列表。

第 120 行：`        )`

解释：结束创建 `ChatSession`。

第 121 行：`        _sessions[session_id] = session`

解释：把新会话保存到全局会话字典里。

第 122 行：`        return session`

解释：返回新创建的会话。

第 123-124 行：空行。

解释：分隔工具函数。

第 125 行：`async def _get_session(session_id: str | None, message: str | None = None) -> ChatSession:`

解释：定义异步函数，用来获取已有会话；如果没有传会话 ID，就创建新会话。

第 126 行：`    if session_id:`

解释：如果请求里有会话 ID，就尝试找已有会话。

第 127 行：`        session = _sessions.get(session_id)`

解释：从 `_sessions` 字典里按 ID 查找会话。找不到会返回 `None`。

第 128 行：`        if session:`

解释：如果找到了会话，就进入下面。

第 129 行：`            return session`

解释：返回找到的会话。

第 130 行：`        raise HTTPException(status_code=404, detail="Session not found")`

解释：如果传了 ID 但没找到会话，就返回 404 错误，意思是“资源不存在”。

第 131 行：空行。

解释：分隔“找已有会话”和“创建新会话”。

第 132 行：`    return await _create_session(_default_title(message))`

解释：如果没有传会话 ID，就根据用户消息生成标题，然后创建新会话。

第 133-134 行：空行。

解释：分隔工具函数和接口定义。

第 135 行：`@app.get("/api/health", response_model=HealthResponse)`

解释：注册一个 GET 接口，路径是 `/api/health`。返回数据会按 `HealthResponse` 校验。

第 136 行：`async def health() -> HealthResponse:`

解释：定义健康检查接口的处理函数。

第 137 行：`    return HealthResponse(status="ok", tools=len(list_tools()))`

解释：返回服务状态 `ok`，并返回当前工具数量。

第 138-139 行：空行。

解释：分隔接口。

第 140 行：`@app.get("/api/tools")`

解释：注册 GET `/api/tools` 接口，用来查看工具列表。

第 141 行：`async def tools() -> list[dict[str, Any]]:`

解释：定义接口函数，返回一个列表，列表里每项都是工具信息字典。

第 142 行：`    return list_tools()`

解释：调用工具注册表里的 `list_tools()` 并返回结果。

第 143-144 行：空行。

解释：分隔接口。

第 145 行：`@app.get("/api/sessions", response_model=list[SessionInfo])`

解释：注册 GET `/api/sessions` 接口，返回会话列表。

第 146 行：`async def list_sessions() -> list[SessionInfo]:`

解释：定义获取会话列表的接口函数。

第 147 行：`    sessions = sorted(_sessions.values(), key=lambda item: item.updated_at, reverse=True)`

解释：把所有会话按更新时间排序。`reverse=True` 表示最新的排在前面。

第 148 行：`    return [session.to_info() for session in sessions]`

解释：把每个内部会话对象转换成 `SessionInfo`，组成列表返回。

第 149-150 行：空行。

解释：分隔接口。

第 151 行：`@app.post("/api/sessions", response_model=SessionInfo)`

解释：注册 POST `/api/sessions` 接口，用来创建新会话。

第 152 行：`async def create_session(request: SessionCreateRequest) -> SessionInfo:`

解释：定义创建会话接口。参数 `request` 会按 `SessionCreateRequest` 校验。

第 153 行：`    session = await _create_session(request.title)`

解释：调用异步创建会话函数，用请求里的标题创建新会话。

第 154 行：`    return session.to_info()`

解释：把内部会话对象转换成前端需要的格式返回。

第 155-156 行：空行。

解释：分隔接口。

第 157 行：`@app.get("/api/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])`

解释：注册 GET 接口，路径里 `{session_id}` 是动态参数，用来获取某个会话的历史消息。

第 158 行：`async def get_session_messages(session_id: str) -> list[ChatMessageResponse]:`

解释：定义获取消息历史的接口函数。`session_id` 来自 URL。

第 159 行：`    session = _sessions.get(session_id)`

解释：按会话 ID 查找会话。

第 160 行：`    if not session:`

解释：如果没有找到会话，就进入下面。

第 161 行：`        raise HTTPException(status_code=404, detail="Session not found")`

解释：返回 404 错误。

第 162 行：`    return [ChatMessageResponse(**message) for message in session.history]`

解释：把历史消息字典转换成 `ChatMessageResponse` 对象列表。`**message` 会把字典展开成参数。

第 163-164 行：空行。

解释：分隔接口。

第 165 行：`@app.delete("/api/sessions/{session_id}")`

解释：注册 DELETE 接口，用来删除某个会话。

第 166 行：`async def delete_session(session_id: str) -> dict[str, bool]:`

解释：定义删除会话接口，返回一个字典，比如 `{"ok": True}`。

第 167 行：`    async with _session_lock:`

解释：删除会话时加锁，避免同时修改 `_sessions`。

第 168 行：`        if session_id not in _sessions:`

解释：判断要删除的会话 ID 是否存在。

第 169 行：`            raise HTTPException(status_code=404, detail="Session not found")`

解释：不存在就返回 404。

第 170 行：`        del _sessions[session_id]`

解释：从字典中删除这个会话。

第 171 行：`    return {"ok": True}`

解释：删除成功后返回成功标记。

第 172-173 行：空行。

解释：分隔接口。

第 174 行：`@app.post("/api/chat", response_model=ChatResponse)`

解释：注册 POST `/api/chat` 接口，这是聊天主接口。

第 175 行：`async def chat(request: ChatRequest) -> ChatResponse:`

解释：定义聊天接口函数。请求体会按 `ChatRequest` 校验。

第 176 行：`    session = await _get_session(request.session_id, request.message)`

解释：根据请求里的会话 ID 获取会话；如果没有 ID，就用消息创建新会话。

第 177 行：空行。

解释：分隔会话获取和 Agent 执行。

第 178 行：`    try:`

解释：尝试运行 Agent，准备捕获可能出现的错误。

第 179 行：`        result = await session.agent.run(request.message)`

解释：调用当前会话的 Agent，让它处理用户消息。`await` 表示等待异步结果。

第 180 行：`    except RuntimeError as exc:`

解释：如果 Agent 运行时出现运行时错误，比如没有 API Key，就进入这里。

第 181 行：`        raise HTTPException(status_code=503, detail=str(exc)) from exc`

解释：把运行时错误转换成 HTTP 503，表示服务暂时不可用。

第 182 行：`    except ValueError as exc:`

解释：如果出现参数或格式错误，就进入这里。

第 183 行：`        raise HTTPException(status_code=400, detail=str(exc)) from exc`

解释：把值错误转换成 HTTP 400，表示客户端请求有问题。

第 184 行：空行。

解释：分隔错误处理和保存历史。

第 185 行：`    session.updated_at = _now()`

解释：更新会话的最后活动时间。

第 186 行：`    if session.title == "新会话":`

解释：如果会话标题还是默认的“新会话”，就准备改成更具体的标题。

第 187 行：`        session.title = _default_title(request.message)`

解释：用用户消息生成一个简短标题。

第 188 行：`    session.history.append({"role": "user", "content": request.message})`

解释：把用户消息加入历史记录。

第 189 行：`    session.history.append({"role": "assistant", "content": result.answer})`

解释：把助手最终回答加入历史记录。

第 190 行：空行。

解释：分隔保存历史和返回响应。

第 191 行：`    return ChatResponse(`

解释：开始创建聊天接口的返回对象。

第 192 行：`        session_id=session.session_id,`

解释：返回当前会话 ID。

第 193 行：`        answer=result.answer,`

解释：返回 Agent 最终答案。

第 194 行：`        steps=[ToolStepResponse(**step.to_dict()) for step in result.steps],`

解释：把 Agent 的每一步工具调用转换成接口返回格式。

第 195 行：`        stopped_by_limit=result.stopped_by_limit,`

解释：返回是否因为达到最大步骤数而停止。

第 196 行：`    )`

解释：结束创建 `ChatResponse`。

第 197-198 行：空行。

解释：分隔 API 代码和静态前端挂载。

第 199 行：`if CLIENT_DIR.exists():`

解释：如果 `client` 文件夹存在，就进入下面逻辑。

第 200 行：`    app.mount("/", StaticFiles(directory=CLIENT_DIR, html=True), name="client")`

解释：把前端静态文件挂载到根路径 `/`。访问后端地址时，就能打开前端页面。

## 5. `server/agent.py`

这个文件是 Agent 的核心，负责“让模型决定是否调用工具，并循环执行”。

第 1 行：`from __future__ import annotations`

解释：开启更灵活的类型标注写法。

第 2 行：空行。

解释：分隔导入语句。

第 3 行：`import asyncio`

解释：导入异步库，用来创建锁。

第 4 行：`import json`

解释：导入 JSON 工具。模型返回的是 JSON 字符串，需要解析。

第 5 行：`import re`

解释：导入正则表达式工具。这里用来识别模型是否把 JSON 包在代码块里。

第 6 行：`from collections.abc import Awaitable, Callable`

解释：导入类型标注工具。`Callable` 表示“可调用的函数”，`Awaitable` 表示“可以 await 的异步结果”。

第 7 行：`from dataclasses import asdict, dataclass`

解释：导入数据类工具。`dataclass` 用来定义数据对象，`asdict` 可以把数据对象变成字典。

第 8 行：`from typing import Any`

解释：导入任意类型 `Any`。

第 9 行：空行。

解释：分隔标准库和项目内部导入。

第 10 行：`from server.defs import build_observation_message, build_system_prompt`

解释：导入构建系统提示词和 observation 消息的函数。

第 11 行：`from server.openai.connector import chat_completion_content`

解释：导入调用 OpenAI 兼容接口的函数。

第 12 行：`from server.tools.registry import list_tools, run_tool`

解释：导入工具列表函数和工具执行函数。

第 13-14 行：空行。

解释：分隔导入和类型别名。

第 15 行：`ChatComplete = Callable[[list[dict[str, str]]], Awaitable[str]]`

解释：定义一个类型别名。它表示：一个函数，接收消息列表，返回一个异步字符串结果。测试时会用假模型函数替代真实模型。

第 16-17 行：空行。

解释：分隔类型别名和数据类。

第 18 行：`@dataclass(slots=True)`

解释：把下面的类变成数据类，并启用 slots 优化。

第 19 行：`class AgentStep:`

解释：定义一次工具调用步骤的数据结构。

第 20 行：`    index: int`

解释：第几步工具调用。

第 21 行：`    tool: str`

解释：工具名称。

第 22 行：`    arguments: dict[str, Any]`

解释：工具参数字典。

第 23 行：`    reason: str`

解释：模型给出的调用理由。

第 24 行：`    observation: str`

解释：工具执行结果。

第 25 行：`    raw_response: str`

解释：模型原始返回内容。

第 26 行：空行。

解释：分隔字段和方法。

第 27 行：`    def to_dict(self) -> dict[str, Any]:`

解释：定义方法，把当前步骤转换成字典。

第 28 行：`        return asdict(self)`

解释：用 `asdict` 自动把数据类对象转成普通字典。

第 29-30 行：空行。

解释：分隔两个数据类。

第 31 行：`@dataclass(slots=True)`

解释：把下面的结果类也变成数据类。

第 32 行：`class AgentResult:`

解释：定义 Agent 一次运行的最终结果结构。

第 33 行：`    answer: str`

解释：最终答案。

第 34 行：`    steps: list[AgentStep]`

解释：工具调用步骤列表。

第 35 行：`    messages: list[dict[str, str]]`

解释：Agent 当前保留的上下文消息列表。

第 36 行：`    stopped_by_limit: bool = False`

解释：是否因为最大步骤数限制而停止。默认是 `False`。

第 37 行：空行。

解释：分隔字段和方法。

第 38 行：`    def to_dict(self) -> dict[str, Any]:`

解释：定义方法，把整个结果转换成字典。

第 39 行：`        return {`

解释：开始返回一个字典。

第 40 行：`            "answer": self.answer,`

解释：字典里放入最终答案。

第 41 行：`            "steps": [step.to_dict() for step in self.steps],`

解释：把每个步骤对象都转换成字典，组成列表。

第 42 行：`            "messages": self.messages,`

解释：放入上下文消息。

第 43 行：`            "stopped_by_limit": self.stopped_by_limit,`

解释：放入是否被步骤限制停止。

第 44 行：`        }`

解释：结束字典。

第 45-46 行：空行。

解释：分隔结果数据类和核心 Agent 类。

第 47 行：`class Agent:`

解释：定义 Agent 类。它负责保存上下文、调用模型、执行工具。

第 48 行：`    def __init__(`

解释：定义构造函数。创建 `Agent()` 时会自动运行。

第 49 行：`        self,`

解释：`self` 代表当前这个 Agent 对象本身。

第 50 行：`        *,`

解释：表示后面的参数必须用关键字传入，比如 `Agent(max_steps=3)`。

第 51 行：`        max_steps: int = 8,`

解释：最多允许调用工具循环 8 步。

第 52 行：`        max_messages: int = 32,`

解释：最多保留 32 条上下文消息。

第 53 行：`        temperature: float = 0,`

解释：模型温度，越低越稳定。这里默认 0。

第 54 行：`        chat_complete: ChatComplete | None = None,`

解释：可以传入一个自定义聊天函数。测试时会传假函数；真实运行时为 `None`。

第 55 行：`    ) -> None:`

解释：构造函数参数列表结束，返回值是 `None`。

第 56 行：`        self.max_steps = max_steps`

解释：把最大步骤数保存到对象里。

第 57 行：`        self.max_messages = max_messages`

解释：把最大消息数保存到对象里。

第 58 行：`        self.temperature = temperature`

解释：把模型温度保存到对象里。

第 59 行：`        self._chat_complete = chat_complete`

解释：保存自定义聊天函数。如果没有，后面会调用真实 OpenAI 接口。

第 60 行：`        self._lock = asyncio.Lock()`

解释：给每个 Agent 创建一把异步锁，防止同一会话同时处理多条消息导致上下文混乱。

第 61 行：`        self.messages: list[dict[str, str]] = [build_system_prompt(list_tools())]`

解释：初始化上下文消息列表。第一条是系统提示词，里面包含可用工具列表。

第 62 行：空行。

解释：分隔构造函数和普通方法。

第 63 行：`    def reset(self) -> None:`

解释：定义重置 Agent 的方法。

第 64 行：`        self.messages = [build_system_prompt(list_tools())]`

解释：把上下文清空，只保留新的系统提示词。

第 65 行：空行。

解释：分隔方法。

第 66 行：`    def _trim_messages(self) -> None:`

解释：定义裁剪上下文的方法，避免消息越来越多。

第 67 行：`        if len(self.messages) <= self.max_messages:`

解释：如果当前消息数没有超过限制，就不需要裁剪。

第 68 行：`            return`

解释：直接结束函数。

第 69 行：空行。

解释：分隔判断和裁剪逻辑。

第 70 行：`        system_prompt = self.messages[0]`

解释：保存第一条系统提示词。系统提示词很重要，不能丢。

第 71 行：`        tail = self.messages[-(self.max_messages - 1) :]`

解释：取最后的若干条消息，数量是 `max_messages - 1`，因为还要留一个位置给系统提示词。

第 72 行：`        self.messages = [system_prompt, *tail]`

解释：重新组成消息列表：第一条系统提示词，加上最近的消息。

第 73 行：空行。

解释：分隔方法。

第 74 行：`    def _extract_json_text(self, text: str) -> str:`

解释：定义一个方法，从模型输出中提取 JSON 文本。

第 75 行：`        stripped = text.strip()`

解释：去掉文本开头和结尾的空白。

第 76 行：空行。

解释：分隔预处理和代码块识别。

第 77 行：`        code_block = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", stripped, re.DOTALL)`

解释：用正则判断整个输出是不是 Markdown 代码块，比如 ```json ... ```。`re.DOTALL` 让 `.` 也能匹配换行。

第 78 行：`        if code_block:`

解释：如果匹配到了代码块，就进入下面。

第 79 行：`            stripped = code_block.group(1).strip()`

解释：取出代码块里面的内容，并去掉两端空白。

第 80 行：空行。

解释：分隔代码块处理和 JSON 判断。

第 81 行：`        if stripped.startswith("{") and stripped.endswith("}"):`

解释：如果文本已经是以 `{` 开始、以 `}` 结束，基本可以认为是 JSON 对象文本。

第 82 行：`            return stripped`

解释：直接返回这段 JSON 文本。

第 83 行：空行。

解释：分隔直接返回和兜底提取。

第 84 行：`        start = stripped.find("{")`

解释：找到第一个 `{` 的位置。

第 85 行：`        end = stripped.rfind("}")`

解释：找到最后一个 `}` 的位置。

第 86 行：`        if start == -1 or end == -1 or end <= start:`

解释：如果没找到 `{` 或 `}`，或者位置不合理，就说明找不到合法 JSON。

第 87 行：`            raise ValueError(f"LLM did not return valid JSON: {text}")`

解释：抛出错误，提示模型没有返回合法 JSON。

第 88 行：空行。

解释：分隔错误判断和返回结果。

第 89 行：`        return stripped[start : end + 1]`

解释：截取从第一个 `{` 到最后一个 `}` 的部分，作为 JSON 文本返回。

第 90 行：空行。

解释：分隔方法。

第 91 行：`    def _parse_json(self, text: str) -> dict[str, Any]:`

解释：定义解析 JSON 的方法，返回字典。

第 92 行：`        parsed = json.loads(self._extract_json_text(text))`

解释：先提取 JSON 文本，再用 `json.loads` 把字符串变成 Python 对象。

第 93 行：`        if not isinstance(parsed, dict):`

解释：判断解析结果是不是字典。

第 94 行：`            raise ValueError("LLM JSON response must be an object")`

解释：如果不是字典，就报错。因为 Agent 约定模型必须返回 JSON 对象。

第 95 行：`        return parsed`

解释：返回解析好的字典。

第 96 行：空行。

解释：分隔方法。

第 97 行：`    async def _call_llm(self) -> tuple[dict[str, Any], str]:`

解释：定义异步方法，用来调用模型，并返回“解析后的字典”和“原始文本”。

第 98 行：`        if self._chat_complete is not None:`

解释：如果传入了自定义聊天函数，就用它。

第 99 行：`            content = await self._chat_complete(list(self.messages))`

解释：把当前消息列表传给自定义函数，并等待它返回模型内容。

第 100 行：`        else:`

解释：如果没有自定义函数，就使用真实接口。

第 101 行：`            content = await chat_completion_content(`

解释：调用 OpenAI 兼容接口，等待模型返回内容。

第 102 行：`                list(self.messages),`

解释：传入当前上下文消息。`list(...)` 是复制一份列表，避免外部修改原列表。

第 103 行：`                temperature=self.temperature,`

解释：传入模型温度。

第 104 行：`            )`

解释：结束接口调用。

第 105 行：空行。

解释：分隔模型调用和上下文更新。

第 106 行：`        self.messages.append({"role": "assistant", "content": content})`

解释：把模型这次返回的原始内容加入上下文，角色是 `assistant`。

第 107 行：`        self._trim_messages()`

解释：裁剪上下文，避免消息太多。

第 108 行：`        return self._parse_json(content), content`

解释：返回解析后的 JSON 字典和原始模型文本。

第 109 行：空行。

解释：分隔方法。

第 110 行：`    async def run(self, user_input: str) -> AgentResult:`

解释：定义 Agent 的主运行方法。传入用户输入，返回 Agent 结果。

第 111 行：`        if not isinstance(user_input, str) or not user_input.strip():`

解释：检查用户输入必须是非空字符串。

第 112 行：`            raise ValueError("user_input must be a non-empty string")`

解释：如果输入无效，就抛出错误。

第 113 行：空行。

解释：分隔输入校验和核心逻辑。

第 114 行：`        async with self._lock:`

解释：进入 Agent 锁保护区域，保证同一个 Agent 一次只处理一个请求。

第 115 行：`            self.messages.append({"role": "user", "content": user_input.strip()})`

解释：把用户消息加入上下文，角色是 `user`，内容去掉首尾空白。

第 116 行：`            self._trim_messages()`

解释：裁剪上下文。

第 117 行：`            steps: list[AgentStep] = []`

解释：创建空列表，用来记录本次运行中调用过的工具步骤。

第 118 行：空行。

解释：分隔准备工作和循环。

第 119 行：`            for index in range(1, self.max_steps + 1):`

解释：开始循环，最多循环 `max_steps` 次。`index` 从 1 开始。

第 120 行：`                result, raw_response = await self._call_llm()`

解释：调用模型，得到解析后的结果和原始响应。

第 121 行：`                result_type = result.get("type")`

解释：从 JSON 里取 `type` 字段，判断模型想要 `action` 还是 `final`。

第 122 行：空行。

解释：分隔类型读取和 final 处理。

第 123 行：`                if result_type == "final":`

解释：如果模型说已经可以最终回答了，就进入这里。

第 124 行：`                    answer = str(result.get("answer", "")).strip()`

解释：取出 `answer` 字段，转成字符串，并去掉首尾空白。

第 125 行：`                    return AgentResult(`

解释：开始返回 Agent 结果。

第 126 行：`                        answer=answer,`

解释：设置最终答案。

第 127 行：`                        steps=steps,`

解释：带上已经执行过的工具步骤。

第 128 行：`                        messages=list(self.messages),`

解释：返回当前上下文消息副本。

第 129 行：`                    )`

解释：结束 `AgentResult` 创建。

第 130 行：空行。

解释：分隔 final 处理和 action 校验。

第 131 行：`                if result_type != "action":`

解释：如果既不是 `final` 也不是 `action`，就说明模型格式不对。

第 132 行：`                    raise ValueError(f"unknown response type: {result_type}")`

解释：抛出错误，说明未知响应类型。

第 133 行：空行。

解释：分隔类型校验和 action 字段读取。

第 134 行：`                tool_name = str(result.get("tool") or "").strip()`

解释：从 JSON 里取工具名；如果没有就用空字符串。

第 135 行：`                arguments = result.get("arguments", {})`

解释：从 JSON 里取工具参数；如果没有就用空字典。

第 136 行：`                reason = str(result.get("reason") or "").strip()`

解释：从 JSON 里取调用理由，转成字符串并去空白。

第 137 行：空行。

解释：分隔字段读取和工具执行。

第 138 行：`                if not tool_name:`

解释：如果工具名为空，就不能执行工具。

第 139 行：`                    observation = "Error: action must include a tool name"`

解释：生成错误 observation，告诉模型 action 必须包含工具名。

第 140 行：`                else:`

解释：如果有工具名，就走正常执行逻辑。

第 141 行：`                    observation = await run_tool(tool_name, arguments)`

解释：调用工具注册表执行工具，并等待工具结果。

第 142 行：空行。

解释：分隔工具执行和步骤记录。

第 143 行：`                steps.append(`

解释：把这次工具调用记录追加到步骤列表。

第 144 行：`                    AgentStep(`

解释：开始创建一个 `AgentStep` 对象。

第 145 行：`                        index=index,`

解释：记录这是第几步。

第 146 行：`                        tool=tool_name,`

解释：记录工具名。

第 147 行：`                        arguments=arguments if isinstance(arguments, dict) else {},`

解释：如果参数是字典就保存，否则保存空字典，避免返回格式混乱。

第 148 行：`                        reason=reason,`

解释：记录模型给出的理由。

第 149 行：`                        observation=observation,`

解释：记录工具结果。

第 150 行：`                        raw_response=raw_response,`

解释：记录模型原始响应。

第 151 行：`                    )`

解释：结束创建 `AgentStep`。

第 152 行：`                )`

解释：结束 `steps.append(...)`。

第 153 行：空行。

解释：分隔步骤记录和上下文更新。

第 154 行：`                self.messages.append(build_observation_message(observation))`

解释：把工具结果包装成一条用户消息，追加到上下文，让模型下一轮知道工具返回了什么。

第 155 行：`                self._trim_messages()`

解释：再次裁剪上下文。

第 156 行：空行。

解释：分隔循环和达到最大步骤后的兜底处理。

第 157 行：`            answer = "任务未在最大步骤数内完成，请缩小问题范围或提高 max_steps。"`

解释：如果循环跑满还没有 final，就设置一个兜底回答，告诉用户没有在最大步骤内完成。

第 158 行：`            self.messages.append(`

解释：把这个兜底回答也加入上下文。

第 159 行：`                {`

解释：开始创建消息字典。

第 160 行：`                    "role": "assistant",`

解释：消息角色是助手。

第 161 行：`                    "content": json.dumps(`

解释：消息内容用 `json.dumps` 转成 JSON 字符串。

第 162 行：`                        {"type": "final", "answer": answer},`

解释：构造一个 final JSON，里面包含兜底答案。

第 163 行：`                        ensure_ascii=False,`

解释：让中文保持原样，不转成 `\u4e2d` 这种形式。

第 164 行：`                    ),`

解释：结束 `json.dumps(...)`。

第 165 行：`                }`

解释：结束消息字典。

第 166 行：`            )`

解释：结束 `messages.append(...)`。

第 167 行：`            self._trim_messages()`

解释：裁剪上下文。

第 168 行：`            return AgentResult(`

解释：返回 Agent 结果。

第 169 行：`                answer=answer,`

解释：返回兜底答案。

第 170 行：`                steps=steps,`

解释：返回已经执行过的工具步骤。

第 171 行：`                messages=list(self.messages),`

解释：返回当前上下文消息副本。

第 172 行：`                stopped_by_limit=True,`

解释：标记这次是因为达到步骤限制而停止。

第 173 行：`            )`

解释：结束 `AgentResult` 创建。

## 6. `server/defs.py`

这个文件定义给模型看的系统提示词，以及工具结果 observation 的包装格式。

第 1 行：`from __future__ import annotations`

解释：开启更灵活的类型标注写法。

第 2 行：空行。

解释：分隔导入。

第 3 行：`from typing import Any`

解释：导入任意类型 `Any`。

第 4-5 行：空行。

解释：分隔导入和常量。

第 6 行：`SYSTEM_PROMPT_TEMPLATE = """`

解释：开始定义一个很长的字符串模板。三个双引号表示多行字符串。

第 7 行：`你是一个可以调用工具完成任务的 AI Agent。`

解释：告诉模型它的角色：它是一个可以使用工具的 Agent。

第 8 行：空行。

解释：提示词里的空行，让提示词结构更清楚。

第 9 行：`你的目标：`

解释：开始告诉模型它的目标。

第 10 行：`1. 理解用户的自然语言任务。`

解释：目标一：看懂用户用普通话说的任务。

第 11 行：`2. 判断是否需要调用工具。`

解释：目标二：决定是否要用计算器、搜索、文件读写等工具。

第 12 行：`3. 需要工具时，输出 action JSON。`

解释：目标三：如果要调用工具，就必须输出 `action` 类型的 JSON。

第 13 行：`4. 工具执行结果会作为 observation 返回给你。`

解释：告诉模型，工具结果会以 observation 的形式发回上下文。

第 14 行：`5. 信息足够时，输出 final JSON，给用户最终答案。`

解释：告诉模型，当信息够了，就输出 `final` 类型 JSON。

第 15 行：空行。

解释：分隔目标和规则。

第 16 行：`重要规则：`

解释：开始列出模型必须遵守的规则。

第 17 行：`- 你只能输出合法 JSON，不要输出 Markdown，不要输出额外解释。`

解释：要求模型不要输出普通文本或 Markdown，只输出 JSON，方便后端解析。

第 18 行：`- 每次回复只能选择一种类型：action 或 final。`

解释：每轮只能二选一：要么调用工具，要么给最终答案。

第 19 行：`- 如果需要计算、查资料、读写文件，必须调用工具，不要凭空编造。`

解释：要求模型遇到需要外部能力的任务时使用工具，减少胡编。

第 20 行：`- action.reason 只写一句简短理由，不要展开隐藏推理过程。`

解释：要求模型只给简短理由，不输出详细思维过程。

第 21 行：`- 如果工具返回错误，尝试修正参数后再次调用，或在 final 中说明失败原因。`

解释：告诉模型工具出错后可以重试，也可以向用户说明失败。

第 22 行：`- 不要调用不存在的工具。`

解释：提醒模型只能调用工具列表里的工具。

第 23 行：`- action.arguments 必须符合工具参数要求。`

解释：提醒模型传给工具的参数要符合说明。

第 24 行：空行。

解释：分隔规则和工具列表。

第 25 行：`可用工具：`

解释：提示词里的工具列表标题。

第 26 行：`{tools}`

解释：这是占位符。后面代码会把真实工具列表填到这里。

第 27 行：空行。

解释：分隔工具列表和输出格式。

第 28 行：`输出格式一：调用工具`

解释：开始说明 action JSON 应该长什么样。

第 29 行：`{{`

解释：这里显示一个 JSON 对象的左大括号。因为 Python `.format()` 也用 `{}`，所以要写成 `{{` 才能表示真正的大括号。

第 30 行：`  "type": "action",`

解释：示例里 `type` 为 `action`，表示要调用工具。

第 31 行：`  "tool": "工具名称",`

解释：示例里 `tool` 字段写工具名称。

第 32 行：`  "arguments": {{`

解释：示例里 `arguments` 是工具参数对象。这里也用 `{{` 转义大括号。

第 33 行：`    "参数名": "参数值"`

解释：示例参数键值对，说明参数名和参数值放在这里。

第 34 行：`  }},`

解释：结束参数对象。`}}` 是转义后的右大括号。

第 35 行：`  "reason": "一句话说明为什么调用这个工具"`

解释：示例里 `reason` 字段说明调用原因。

第 36 行：`}}`

解释：结束 action JSON 示例。

第 37 行：空行。

解释：分隔两个输出格式。

第 38 行：`输出格式二：最终回答`

解释：开始说明 final JSON 应该长什么样。

第 39 行：`{{`

解释：开始 final JSON 示例对象。

第 40 行：`  "type": "final",`

解释：`type` 为 `final`，表示这是最终回答。

第 41 行：`  "answer": "给用户的最终答案"`

解释：`answer` 字段放给用户看的答案。

第 42 行：`}}`

解释：结束 final JSON 示例。

第 43 行：空行。

解释：分隔格式和示例。

第 44 行：`示例 1：`

解释：开始第一个示例。

第 45 行：`用户：计算 12 * (8 + 3)`

解释：示例用户提出一个数学计算任务。

第 46 行：空行。

解释：提示词里的格式分隔。

第 47 行：`你应该输出：`

解释：告诉模型遇到这个任务时应该输出下面的 JSON。

第 48 行：`{{`

解释：开始示例 JSON。

第 49 行：`  "type": "action",`

解释：示例告诉模型这时应该选择 `action`。

第 50 行：`  "tool": "calculator",`

解释：示例工具名是 `calculator`。

第 51 行：`  "arguments": {{`

解释：开始工具参数。

第 52 行：`    "expression": "12 * (8 + 3)"`

解释：把要计算的数学表达式放到 `expression` 参数里。

第 53 行：`  }},`

解释：结束参数对象。

第 54 行：`  "reason": "用户需要进行数学计算。"`

解释：给出简短调用理由。

第 55 行：`}}`

解释：结束示例 JSON。

第 56 行：空行。

解释：分隔示例。

第 57 行：`示例 2：`

解释：开始第二个示例。

第 58 行：`用户：把“你好”写入 hello.txt`

解释：示例用户要求写文件。

第 59 行：空行。

解释：提示词里的格式分隔。

第 60 行：`你应该输出：`

解释：告诉模型应该输出下面的 action JSON。

第 61 行：`{{`

解释：开始示例 JSON。

第 62 行：`  "type": "action",`

解释：选择 action，因为要调用写文件工具。

第 63 行：`  "tool": "write_file",`

解释：工具名是 `write_file`。

第 64 行：`  "arguments": {{`

解释：开始写文件工具的参数。

第 65 行：`    "file_path": "hello.txt",`

解释：文件路径参数是 `hello.txt`。

第 66 行：`    "content": "你好"`

解释：要写入文件的内容是“你好”。

第 67 行：`  }},`

解释：结束参数对象。

第 68 行：`  "reason": "用户要求写入本地文件。"`

解释：给出调用写文件工具的理由。

第 69 行：`}}`

解释：结束示例 JSON。

第 70 行：空行。

解释：分隔示例。

第 71 行：`示例 3：`

解释：开始第三个示例。

第 72 行：`当 observation 已经返回计算结果 132 后，你应该输出：`

解释：告诉模型：当工具已经返回了结果，就应该给最终答案。

第 73 行：`{{`

解释：开始 final JSON 示例。

第 74 行：`  "type": "final",`

解释：选择 final。

第 75 行：`  "answer": "计算结果是 132。"`

解释：最终答案写在 `answer` 字段。

第 76 行：`}}`

解释：结束 final JSON 示例。

第 77 行：`""".strip()`

解释：结束多行字符串，并用 `.strip()` 去掉字符串开头和结尾多余空白。

第 78-79 行：空行。

解释：分隔常量和函数。

第 80 行：`def build_system_prompt(tools: list[dict[str, Any]]) -> dict[str, str]:`

解释：定义函数，根据工具列表生成系统提示词消息。

第 81 行：`    tools_text = "\n".join(`

解释：开始把工具列表拼成多行文本。`\n` 表示换行。

第 82 行：`        f"- {tool['name']}: {tool['description']} 参数: {tool['parameters']}"`

解释：每个工具拼成一行，包含工具名称、描述和参数说明。

第 83 行：`        for tool in tools`

解释：对传入的每个工具都执行第 82 行的拼接。

第 84 行：`    )`

解释：结束 `join(...)` 调用。

第 85 行：空行。

解释：分隔工具文本生成和返回消息。

第 86 行：`    return {`

解释：开始返回一个消息字典。

第 87 行：`        "role": "system",`

解释：消息角色是 `system`，表示系统指令。

第 88 行：`        "content": SYSTEM_PROMPT_TEMPLATE.format(tools=tools_text),`

解释：把工具文本填进 `{tools}` 占位符，得到完整系统提示词。

第 89 行：`    }`

解释：结束消息字典。

第 90-91 行：空行。

解释：分隔函数。

第 92 行：`def build_observation_message(observation: str) -> dict[str, str]:`

解释：定义函数，把工具执行结果包装成一条消息。

第 93 行：`    return {`

解释：开始返回消息字典。

第 94 行：`        "role": "user",`

解释：角色写成 `user`。这相当于把工具结果作为新信息交给模型。

第 95 行：`        "content": (`

解释：开始拼接消息内容。括号里的多个字符串会自动连起来。

第 96 行：`            "Observation:\n"`

解释：消息内容先写 `Observation:`，然后换行。

第 97 行：`            f"{observation}\n\n"`

解释：插入真实工具结果，再加两个换行。

第 98 行：`            "请根据 observation 继续。如果任务已经完成，输出 final JSON；"`

解释：提醒模型根据 observation 继续；如果任务完成就输出 final。

第 99 行：`            "如果还需要更多信息，继续输出 action JSON。"`

解释：提醒模型如果还不够，就继续输出 action。

第 100 行：`        ),`

解释：结束内容拼接。

第 101 行：`    }`

解释：结束消息字典。

## 7. `server/openai/__init__.py`

这个文件让 `server/openai` 成为一个 Python 包。

第 1 行：`"""OpenAI-compatible connector package."""`

解释：模块文档字符串，说明这个包用于 OpenAI 兼容接口连接。

## 8. `server/openai/connector.py`

这个文件负责读取环境变量，并调用 OpenAI 兼容模型接口。

第 1 行：`from __future__ import annotations`

解释：开启更灵活的类型标注写法。

第 2 行：空行。

解释：分隔导入。

第 3 行：`import os`

解释：导入操作系统环境变量相关工具。

第 4 行：`from typing import Any`

解释：导入任意类型 `Any`。

第 5 行：空行。

解释：分隔导入和可选依赖处理。

第 6 行：`try:`

解释：尝试导入 `.env` 读取工具。

第 7 行：`    from dotenv import load_dotenv`

解释：导入 `load_dotenv`，用于读取 `.env` 文件中的环境变量。

第 8 行：`except ImportError:  # pragma: no cover - dependency is declared for runtime`

解释：如果没有安装 `python-dotenv`，就进入这里。注释表示测试覆盖率可以忽略这一分支。

第 9 行：`    def load_dotenv(*_: Any, **__: Any) -> bool:`

解释：定义一个备用函数，参数可以接收任意内容，返回布尔值。

第 10 行：`        return False`

解释：备用函数什么也不做，只返回 `False`。

第 11 行：空行。

解释：分隔两个可选依赖处理块。

第 12 行：`try:`

解释：尝试导入 OpenAI SDK。

第 13 行：`    from openai import AsyncOpenAI`

解释：导入异步 OpenAI 客户端类。

第 14 行：`except ImportError:  # pragma: no cover - dependency is declared for runtime`

解释：如果没有安装 `openai` 包，就进入这里。

第 15 行：`    AsyncOpenAI = None  # type: ignore[assignment]`

解释：把 `AsyncOpenAI` 设为 `None`，后面会据此报出更友好的错误。注释是给类型检查工具看的。

第 16-17 行：空行。

解释：分隔导入和常量。

第 18 行：`DEFAULT_MODEL = "gpt-4o-mini"`

解释：设置默认模型名称。

第 19 行：`_client: Any | None = None`

解释：准备一个全局客户端缓存。开始时还没有创建，所以是 `None`。

第 20-21 行：空行。

解释：分隔常量和函数。

第 22 行：`def _env(primary: str, legacy: str | None = None, default: str | None = None) -> str | None:`

解释：定义读取环境变量的辅助函数。它会优先读新名字，再读旧名字，最后用默认值。

第 23 行：`    return os.getenv(primary) or (os.getenv(legacy) if legacy else None) or default`

解释：先读 `primary`；如果没有且提供了 `legacy`，就读旧变量名；再没有就返回默认值。

第 24-25 行：空行。

解释：分隔函数。

第 26 行：`def load_settings() -> dict[str, str | None]:`

解释：定义函数，用来读取 OpenAI 相关配置。

第 27 行：`    load_dotenv()`

解释：加载 `.env` 文件，把里面的变量放入环境变量。

第 28 行：`    return {`

解释：开始返回配置字典。

第 29 行：`        "api_key": _env("OPENAI_API_KEY", "api_key"),`

解释：读取 API Key。优先用 `OPENAI_API_KEY`，兼容旧名字 `api_key`。

第 30 行：`        "base_url": _env("OPENAI_BASE_URL", "base_url"),`

解释：读取接口地址。优先用 `OPENAI_BASE_URL`，兼容旧名字 `base_url`。

第 31 行：`        "model": _env("OPENAI_MODEL", "model", DEFAULT_MODEL),`

解释：读取模型名。优先用 `OPENAI_MODEL`，兼容旧名字 `model`，再没有就用默认模型。

第 32 行：`    }`

解释：结束配置字典。

第 33-34 行：空行。

解释：分隔函数。

第 35 行：`def get_model() -> str:`

解释：定义函数，获取当前要使用的模型名。

第 36 行：`    settings = load_settings()`

解释：读取配置。

第 37 行：`    return str(settings["model"] or DEFAULT_MODEL)`

解释：返回模型名。如果配置为空，就返回默认模型。

第 38-39 行：空行。

解释：分隔函数。

第 40 行：`def get_async_client() -> Any:`

解释：定义函数，获取异步 OpenAI 客户端。

第 41 行：`    global _client`

解释：声明接下来要使用并可能修改全局变量 `_client`。

第 42 行：空行。

解释：分隔变量声明和依赖检查。

第 43 行：`    if AsyncOpenAI is None:`

解释：如果 OpenAI SDK 没有成功导入，就进入这里。

第 44 行：`        raise RuntimeError(`

解释：准备抛出运行时错误。

第 45 行：`            "openai is not installed. Install the conda environment before starting the agent."`

解释：错误信息：没有安装 `openai`，需要先安装环境。

第 46 行：`        )`

解释：结束错误抛出。

第 47 行：空行。

解释：分隔依赖检查和客户端创建。

第 48 行：`    if _client is None:`

解释：如果之前还没创建过客户端，就创建一个。

第 49 行：`        settings = load_settings()`

解释：读取配置。

第 50 行：`        api_key = settings["api_key"]`

解释：取出 API Key。

第 51 行：`        base_url = settings["base_url"]`

解释：取出接口地址。

第 52 行：空行。

解释：分隔取值和校验。

第 53 行：`        if not api_key:`

解释：如果没有 API Key，就不能调用模型。

第 54 行：`            raise RuntimeError(`

解释：准备抛出运行时错误。

第 55 行：`                "Missing OPENAI_API_KEY. Copy .env.example to .env and fill in your key."`

解释：错误信息：缺少 `OPENAI_API_KEY`，需要复制 `.env.example` 并填写 key。

第 56 行：`            )`

解释：结束错误抛出。

第 57 行：空行。

解释：分隔校验和参数准备。

第 58 行：`        kwargs: dict[str, str] = {"api_key": api_key}`

解释：准备创建客户端的参数字典，先放入 API Key。

第 59 行：`        if base_url:`

解释：如果配置了自定义接口地址，就进入下面。

第 60 行：`            kwargs["base_url"] = base_url`

解释：把自定义接口地址加入参数字典。

第 61 行：空行。

解释：分隔参数准备和创建客户端。

第 62 行：`        _client = AsyncOpenAI(**kwargs)`

解释：创建异步 OpenAI 客户端，并缓存到 `_client`。`**kwargs` 表示把字典展开成函数参数。

第 63 行：空行。

解释：分隔创建和返回。

第 64 行：`    return _client`

解释：返回缓存好的客户端。

第 65-66 行：空行。

解释：分隔函数。

第 67 行：`async def chat_completion_content(`

解释：定义异步函数，用来调用聊天补全接口并返回文本内容。

第 68 行：`    messages: list[dict[str, str]],`

解释：参数 `messages` 是消息列表。

第 69 行：`    *,`

解释：表示后面的参数必须用关键字传入。

第 70 行：`    model: str | None = None,`

解释：可以指定模型名；默认 `None`，表示使用配置里的模型。

第 71 行：`    temperature: float = 0,`

解释：模型温度，默认 0。

第 72 行：`    timeout: float = 60,`

解释：请求超时时间，默认 60 秒。

第 73 行：`) -> str:`

解释：函数参数结束，返回字符串。

第 74 行：`    response = await get_async_client().chat.completions.create(`

解释：获取客户端，调用聊天补全接口，并等待结果。

第 75 行：`        model=model or get_model(),`

解释：如果函数参数传了模型就用传入的，否则用配置里的模型。

第 76 行：`        messages=messages,`

解释：把上下文消息传给模型。

第 77 行：`        temperature=temperature,`

解释：传入温度。

第 78 行：`        timeout=timeout,`

解释：传入超时时间。

第 79 行：`    )`

解释：结束接口调用。

第 80 行：空行。

解释：分隔接口响应和内容提取。

第 81 行：`    content = response.choices[0].message.content`

解释：从模型响应里取第一条候选答案的文本内容。

第 82 行：`    if not content:`

解释：如果内容为空，就进入下面。

第 83 行：`        raise ValueError("LLM returned empty content")`

解释：抛出错误，说明模型返回了空内容。

第 84 行：空行。

解释：分隔校验和返回。

第 85 行：`    return content`

解释：返回模型文本内容。

第 86-87 行：空行。

解释：分隔函数。

第 88 行：`async def test_loaded() -> str:`

解释：定义一个测试模型是否能调用成功的辅助函数。

第 89 行：`    return await chat_completion_content(`

解释：调用聊天补全函数并返回结果。

第 90 行：`        [{"role": "user", "content": "Reply with one short hello."}],`

解释：传入一条用户消息，要求模型回复一句简短 hello。

第 91 行：`        temperature=0,`

解释：温度设为 0，让回复更稳定。

第 92 行：`    )`

解释：结束函数调用。

## 9. `server/tools/__init__.py`

这个文件把常用工具函数集中导出，方便别人从 `server.tools` 导入。

第 1 行：`"""Built-in tools for the demo agent"""`

解释：模块文档字符串，说明这里是内置工具。

第 2-3 行：空行。

解释：分隔文档字符串和导入。

第 4 行：`from server.tools.calculator import calculate`

解释：从计算器模块导入 `calculate` 函数。

第 5 行：`from server.tools.file_io import read_file, write_file`

解释：从文件工具模块导入读文件和写文件函数。

第 6 行：`from server.tools.wiki import wiki_search`

解释：从维基百科工具模块导入搜索函数。

第 7 行：`from server.tools.registry import run_tool`

解释：从工具注册表导入统一执行工具的函数。

第 8 行：空行。

解释：分隔导入和导出列表。

第 9 行：`__all__ = [`

解释：定义这个模块公开导出的名字列表。

第 10 行：`    "calculate",`

解释：公开导出 `calculate`。

第 11 行：`    "read_file",`

解释：公开导出 `read_file`。

第 12 行：`    "write_file",`

解释：公开导出 `write_file`。

第 13 行：`    "wiki_search",`

解释：公开导出 `wiki_search`。

第 14 行：`    "run_tool",`

解释：公开导出 `run_tool`。

第 15 行：`]`

解释：结束导出列表。

第 16-17 行：空行。

解释：文件结尾的空行，没有执行作用。

## 10. `server/tools/registry.py`

这个文件是工具注册中心：告诉 Agent 有哪些工具、怎么调用工具。

第 1 行：`from __future__ import annotations`

解释：开启更灵活的类型标注写法。

第 2 行：空行。

解释：分隔导入。

第 3 行：`import asyncio`

解释：导入异步库。这里用 `asyncio.to_thread` 把同步工具放到线程里执行。

第 4 行：`import inspect`

解释：导入检查工具。这里用来判断一个函数是不是异步函数。

第 5 行：`from dataclasses import dataclass`

解释：导入数据类装饰器。

第 6 行：`from typing import Any, Callable`

解释：导入类型工具。`Callable` 表示函数，`Any` 表示任意类型。

第 7 行：空行。

解释：分隔标准库和工具导入。

第 8 行：`from server.tools.calculator import calculate`

解释：导入计算器函数。

第 9 行：`from server.tools.file_io import read_file, write_file`

解释：导入文件读写函数。

第 10 行：`from server.tools.wiki import wiki_search`

解释：导入维基百科搜索函数。

第 11-12 行：空行。

解释：分隔导入和工具数据结构。

第 13 行：`@dataclass(frozen=True)`

解释：把下面的 `Tool` 类变成数据类。`frozen=True` 表示创建后不能修改字段。

第 14 行：`class Tool:`

解释：定义工具元信息结构。

第 15 行：`    name: str`

解释：工具名称。

第 16 行：`    func: Callable[..., Any]`

解释：工具对应的真实函数。`...` 表示参数不限，返回值任意。

第 17 行：`    description: str`

解释：工具描述。

第 18 行：`    parameters: dict[str, str]`

解释：工具参数说明字典。

第 19-20 行：空行。

解释：分隔工具类和工具注册表。

第 21 行：`TOOLS: dict[str, Tool] = {`

解释：创建工具注册表。键是工具名，值是 `Tool` 对象。

第 22 行：`    "calculator": Tool(`

解释：注册一个名为 `calculator` 的工具。

第 23 行：`        name="calculator",`

解释：设置工具名。

第 24 行：`        func=calculate,`

解释：指定真实执行函数是 `calculate`。

第 25 行：`        description="Evaluate a safe mathematical expression.",`

解释：工具描述：计算安全的数学表达式。

第 26 行：`        parameters={`

解释：开始写工具参数说明。

第 27 行：`            "expression": "A mathematical expression, for example: 1 + 2 * sqrt(9).",`

解释：说明 `expression` 参数是数学表达式。

第 28 行：`        },`

解释：结束参数说明。

第 29 行：`    ),`

解释：结束 `calculator` 工具定义。

第 30 行：`    "wiki_search": Tool(`

解释：注册维基百科搜索工具。

第 31 行：`        name="wiki_search",`

解释：设置工具名。

第 32 行：`        func=wiki_search,`

解释：指定真实执行函数是 `wiki_search`。

第 33 行：`        description="Search Wikipedia and return concise encyclopedic results.",`

解释：工具描述：搜索维基百科并返回简洁百科结果。

第 34 行：`        parameters={`

解释：开始写参数说明。

第 35 行：`            "query": "The keyword or question to search.",`

解释：`query` 是要搜索的关键词或问题。

第 36 行：`            "language": "Optional language code, for example: zh or en.",`

解释：`language` 是可选语言代码，比如中文 `zh` 或英文 `en`。

第 37 行：`            "limit": "Optional result count from 1 to 5.",`

解释：`limit` 是可选结果数量，范围 1 到 5。

第 38 行：`            "sentences": "Optional summary sentence count from 1 to 5.",`

解释：`sentences` 是可选摘要句数，范围 1 到 5。

第 39 行：`        },`

解释：结束参数说明。

第 40 行：`    ),`

解释：结束 `wiki_search` 工具定义。

第 41 行：`    "read_file": Tool(`

解释：注册读文件工具。

第 42 行：`        name="read_file",`

解释：设置工具名。

第 43 行：`        func=read_file,`

解释：指定真实执行函数是 `read_file`。

第 44 行：`        description="Read a text file from the project workspace.",`

解释：工具描述：从项目工作区读取文本文件。

第 45 行：`        parameters={`

解释：开始写参数说明。

第 46 行：`            "file_path": "Path of the file to read, relative to the project root.",`

解释：`file_path` 是要读取的文件路径，相对项目根目录。

第 47 行：`            "encoding": "Optional text encoding, default utf-8.",`

解释：`encoding` 是可选文本编码，默认 UTF-8。

第 48 行：`        },`

解释：结束参数说明。

第 49 行：`    ),`

解释：结束 `read_file` 工具定义。

第 50 行：`    "write_file": Tool(`

解释：注册写文件工具。

第 51 行：`        name="write_file",`

解释：设置工具名。

第 52 行：`        func=write_file,`

解释：指定真实执行函数是 `write_file`。

第 53 行：`        description="Write text content to a file in the project workspace.",`

解释：工具描述：向项目工作区内的文件写入文本。

第 54 行：`        parameters={`

解释：开始写参数说明。

第 55 行：`            "file_path": "Path of the file to write, relative to the project root.",`

解释：`file_path` 是要写入的文件路径。

第 56 行：`            "content": "Text content to write into the file.",`

解释：`content` 是要写进文件的文本。

第 57 行：`            "append": "Optional boolean. If true, append instead of overwrite.",`

解释：`append` 是可选布尔值；为真时追加内容，否则覆盖文件。

第 58 行：`            "encoding": "Optional text encoding, default utf-8.",`

解释：`encoding` 是可选文本编码，默认 UTF-8。

第 59 行：`        },`

解释：结束参数说明。

第 60 行：`    ),`

解释：结束 `write_file` 工具定义。

第 61 行：`}`

解释：结束整个工具注册表。

第 62-63 行：空行。

解释：分隔注册表和函数。

第 64 行：`def list_tools() -> list[dict[str, Any]]:`

解释：定义函数，用来列出所有工具的信息。

第 65 行：`    return [`

解释：开始返回一个列表。

第 66 行：`        {`

解释：开始创建单个工具信息字典。

第 67 行：`            "name": tool.name,`

解释：放入工具名。

第 68 行：`            "description": tool.description,`

解释：放入工具描述。

第 69 行：`            "parameters": tool.parameters,`

解释：放入工具参数说明。

第 70 行：`        }`

解释：结束单个工具信息字典。

第 71 行：`        for tool in TOOLS.values()`

解释：对注册表中的每个工具都生成一个字典。

第 72 行：`    ]`

解释：结束列表。

第 73-74 行：空行。

解释：分隔函数。

第 75 行：`def get_tool(tool_name: str) -> Tool:`

解释：定义函数，根据工具名获取工具对象。

第 76 行：`    if not isinstance(tool_name, str) or not tool_name.strip():`

解释：检查工具名必须是非空字符串。

第 77 行：`        raise ValueError("tool_name must be a non-empty string")`

解释：工具名无效时抛出错误。

第 78 行：空行。

解释：分隔校验和查找。

第 79 行：`    normalized_name = tool_name.strip()`

解释：去掉工具名前后的空白。

第 80 行：`    if normalized_name not in TOOLS:`

解释：如果工具名不在注册表中，就进入下面。

第 81 行：`        available = ", ".join(sorted(TOOLS))`

解释：把所有可用工具名排序并拼成字符串，方便报错提示。

第 82 行：`        raise ValueError(f"Unknown tool: {normalized_name}. Available tools: {available}")`

解释：抛出错误，告诉用户未知工具名以及可用工具。

第 83 行：空行。

解释：分隔错误处理和返回。

第 84 行：`    return TOOLS[normalized_name]`

解释：返回找到的工具对象。

第 85-86 行：空行。

解释：分隔函数。

第 87 行：`async def _call_tool(tool: Tool, arguments: dict[str, Any]) -> Any:`

解释：定义异步函数，真正调用一个工具。

第 88 行：`    if inspect.iscoroutinefunction(tool.func):`

解释：判断工具函数是不是异步函数。

第 89 行：`        return await tool.func(**arguments)`

解释：如果是异步函数，就直接 `await` 调用。`**arguments` 表示把参数字典展开。

第 90 行：空行。

解释：分隔异步工具和同步工具处理。

第 91 行：`    result = await asyncio.to_thread(tool.func, **arguments)`

解释：如果工具是普通同步函数，就放到线程里执行，避免阻塞异步服务。

第 92 行：`    if inspect.isawaitable(result):`

解释：如果同步函数返回的结果本身又可以 await，就进入下面。

第 93 行：`        return await result`

解释：等待这个可 await 的结果。

第 94 行：`    return result`

解释：返回普通结果。

第 95-96 行：空行。

解释：分隔函数。

第 97 行：`async def run_tool(`

解释：定义统一工具执行入口。

第 98 行：`    tool_name: str,`

解释：参数一是工具名。

第 99 行：`    arguments: dict[str, Any] | None = None,`

解释：参数二是工具参数字典，可以为空。

第 100 行：`    **kwargs: Any,`

解释：还可以额外接收关键字参数。

第 101 行：`) -> str:`

解释：函数返回字符串，因为 observation 最终要给模型看。

第 102 行：`    try:`

解释：开始尝试执行工具，后面会统一捕获错误。

第 103 行：`        tool = get_tool(tool_name)`

解释：根据工具名获取工具对象。

第 104 行：空行。

解释：分隔工具查找和参数处理。

第 105 行：`        if arguments is None:`

解释：如果没有传参数字典，就进入下面。

第 106 行：`            arguments = {}`

解释：把参数设为空字典。

第 107 行：空行。

解释：分隔默认值和类型校验。

第 108 行：`        if not isinstance(arguments, dict):`

解释：如果参数不是字典，就不能正确传给工具。

第 109 行：`            return "Error: tool arguments must be a dictionary"`

解释：返回错误字符串，而不是让程序崩溃。

第 110 行：空行。

解释：分隔校验和调用。

第 111 行：`        final_arguments = {**arguments, **kwargs}`

解释：合并参数字典和额外关键字参数。后面的 `kwargs` 会覆盖前面的同名参数。

第 112 行：`        result = await _call_tool(tool, final_arguments)`

解释：真正调用工具，并等待结果。

第 113 行：空行。

解释：分隔调用和结果处理。

第 114 行：`        if result is None:`

解释：如果工具没有返回值，就进入下面。

第 115 行：`            return ""`

解释：把空结果转成空字符串。

第 116 行：空行。

解释：分隔空值处理和正常返回。

第 117 行：`        return str(result)`

解释：把工具结果转成字符串返回。

第 118 行：空行。

解释：分隔正常逻辑和异常处理。

第 119 行：`    except TypeError as exc:`

解释：如果工具参数不匹配，比如缺参数或多参数，就进入这里。

第 120 行：`        return f"Error: invalid arguments for tool '{tool_name}': {exc}"`

解释：返回参数错误信息。

第 121 行：`    except Exception as exc:`

解释：捕获其他所有异常。

第 122 行：`        return f"Error: {exc}"`

解释：把异常转成错误字符串返回给 Agent。

第 123-124 行：空行。

解释：分隔函数。

第 125 行：`async def run_tool_from_action(action: dict[str, Any]) -> str:`

解释：定义函数，可以直接从一个 action 字典执行工具。

第 126 行：`    if not isinstance(action, dict):`

解释：检查 action 必须是字典。

第 127 行：`        return "Error: action must be a dictionary"`

解释：不是字典就返回错误。

第 128 行：空行。

解释：分隔校验和字段读取。

第 129 行：`    tool_name = action.get("tool") or action.get("name")`

解释：从 action 里取工具名，兼容字段名 `tool` 或 `name`。

第 130 行：`    arguments = action.get("arguments") or action.get("args") or {}`

解释：从 action 里取参数，兼容字段名 `arguments` 或 `args`；没有就用空字典。

第 131 行：空行。

解释：分隔字段读取和工具名校验。

第 132 行：`    if not tool_name:`

解释：如果没有工具名，就进入下面。

第 133 行：`        return "Error: action must include a tool name"`

解释：返回缺少工具名的错误。

第 134 行：空行。

解释：分隔校验和执行。

第 135 行：`    return await run_tool(tool_name, arguments)`

解释：调用统一工具执行函数，并返回结果。

## 11. `server/tools/calculator.py`

这个文件实现安全计算器。它没有直接使用危险的 `eval`，而是解析 Python 的 AST 语法树，只允许白名单里的运算。

第 1 行：`import ast`

解释：导入 Python 的语法树工具，用来解析数学表达式。

第 2 行：`import math`

解释：导入数学库，提供 `sin`、`sqrt`、`pi` 等函数和常量。

第 3 行：`import operator`

解释：导入运算符函数，比如加法、减法、乘法。

第 4 行：`from typing import Any`

解释：导入任意类型 `Any`。

第 5 行：空行。

解释：分隔导入和常量。

第 6 行：`OPS = {`

解释：开始定义允许使用的运算符映射表。

第 7 行：`    ast.Add: operator.add,`

解释：允许加法，把 AST 里的加号映射到真正的加法函数。

第 8 行：`    ast.Sub: operator.sub,`

解释：允许减法。

第 9 行：`    ast.Mult: operator.mul,`

解释：允许乘法。

第 10 行：`    ast.Div: operator.truediv,`

解释：允许除法。

第 11 行：`    ast.Mod: operator.mod,`

解释：允许取余。

第 12 行：`    ast.Pow: operator.pow,`

解释：允许乘方，比如 `2 ** 3`。

第 13 行：`    ast.UAdd: operator.pos,`

解释：允许一元正号，比如 `+3`。

第 14 行：`    ast.USub: operator.neg,`

解释：允许一元负号，比如 `-3`。

第 15 行：`}`

解释：结束运算符映射表。

第 16 行：`FUNCS = {`

解释：开始定义允许调用的函数白名单。

第 17 行：`    "sin": math.sin,`

解释：允许正弦函数。

第 18 行：`    "cos": math.cos,`

解释：允许余弦函数。

第 19 行：`    "tan": math.tan,`

解释：允许正切函数。

第 20 行：`    "sqrt": math.sqrt,`

解释：允许平方根函数。

第 21 行：`    "log": math.log,`

解释：允许自然对数函数。

第 22 行：`    "log10": math.log10,`

解释：允许以 10 为底的对数函数。

第 23 行：`    "exp": math.exp,`

解释：允许指数函数。

第 24 行：`    "abs": abs,`

解释：允许绝对值函数。

第 25 行：`    "ceil": math.ceil,`

解释：允许向上取整函数。

第 26 行：`    "floor": math.floor,`

解释：允许向下取整函数。

第 27 行：`}`

解释：结束函数白名单。

第 28 行：`CONSTANTS = {`

解释：开始定义允许使用的数学常量。

第 29 行：`    "pi": math.pi,`

解释：允许使用圆周率 `pi`。

第 30 行：`    "e": math.e,`

解释：允许使用自然常数 `e`。

第 31 行：`    "tau": math.tau,`

解释：允许使用 `tau`，它等于 `2 * pi`。

第 32 行：`}`

解释：结束常量表。

第 33 行：`MAX_ABS_VALUE = 10**100`

解释：设置允许结果的最大绝对值，防止算出特别巨大的数字。

第 34 行：`MAX_POWER_EXPONENT = 100`

解释：设置乘方指数最大值，防止 `2 ** 999999` 这类计算拖垮程序。

第 35-36 行：空行。

解释：分隔常量和函数。

第 37 行：`def _ensure_safe_number(value: Any) -> Any:`

解释：定义辅助函数，检查数字是否过大。

第 38 行：`    if isinstance(value, (int, float)) and abs(value) > MAX_ABS_VALUE:`

解释：如果值是整数或浮点数，并且绝对值超过上限，就进入下面。

第 39 行：`        raise ValueError("calculation result is too large")`

解释：抛出错误，说明计算结果太大。

第 40 行：`    return value`

解释：如果安全，就返回原值。

第 41-42 行：空行。

解释：分隔函数。

第 43 行：`def _eval_node(node: ast.AST) -> Any:`

解释：定义递归求值函数。它接收 AST 节点，算出这个节点代表的值。

第 44 行：`    if isinstance(node, ast.Expression):`

解释：如果节点是整个表达式的根节点，就进入下面。

第 45 行：`        return _eval_node(node.body)`

解释：继续计算表达式里面真正的主体。

第 46 行：空行。

解释：分隔不同节点类型。

第 47 行：`    if isinstance(node, ast.Constant):`

解释：如果节点是常量，比如 `123` 或 `"abc"`，就进入下面。

第 48 行：`        if isinstance(node.value, bool):`

解释：先判断是不是布尔值 `True` 或 `False`。

第 49 行：`            raise ValueError("Boolean constants are not supported")`

解释：不支持布尔值，因为计算器只做数字计算。

第 50 行：`        if isinstance(node.value, (int, float)):`

解释：如果常量是整数或小数，就允许。

第 51 行：`            return node.value`

解释：返回这个数字。

第 52 行：`        raise ValueError("Only numeric constants are supported")`

解释：如果常量不是数字，就报错。

第 53 行：空行。

解释：分隔不同节点类型。

第 54 行：`    if isinstance(node, ast.Name):`

解释：如果节点是名字，比如 `pi` 或 `x`，就进入下面。

第 55 行：`        if node.id in CONSTANTS:`

解释：判断这个名字是否在允许的常量表里。

第 56 行：`            return CONSTANTS[node.id]`

解释：如果是允许常量，就返回对应数值。

第 57 行：`        raise ValueError(f"Unknown constant: {node.id}")`

解释：如果不是允许常量，就报错。

第 58 行：空行。

解释：分隔不同节点类型。

第 59 行：`    if isinstance(node, ast.BinOp):`

解释：如果节点是二元运算，比如 `1 + 2`，就进入下面。

第 60 行：`        op_type = type(node.op)`

解释：取出运算符类型，比如加法、乘法。

第 61 行：`        if op_type not in OPS:`

解释：检查这个运算符是否在白名单里。

第 62 行：`            raise ValueError(f"Unsupported operator: {op_type.__name__}")`

解释：不支持的运算符就报错。

第 63 行：`        left = _eval_node(node.left)`

解释：递归计算左边的表达式。

第 64 行：`        right = _eval_node(node.right)`

解释：递归计算右边的表达式。

第 65 行：`        if op_type is ast.Pow and abs(right) > MAX_POWER_EXPONENT:`

解释：如果是乘方，并且指数太大，就进入下面。

第 66 行：`            raise ValueError("power exponent is too large")`

解释：抛出指数过大的错误。

第 67 行：`        return _ensure_safe_number(OPS[op_type](left, right))`

解释：调用对应运算函数计算结果，再检查结果是否过大。

第 68 行：空行。

解释：分隔不同节点类型。

第 69 行：`    if isinstance(node, ast.UnaryOp):`

解释：如果节点是一元运算，比如 `-5`，就进入下面。

第 70 行：`        op_type = type(node.op)`

解释：取出一元运算符类型。

第 71 行：`        if op_type not in OPS:`

解释：检查这个一元运算符是否允许。

第 72 行：`            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")`

解释：不允许就报错。

第 73 行：`        return _ensure_safe_number(OPS[op_type](_eval_node(node.operand)))`

解释：先计算被操作的值，再执行一元运算，并检查结果大小。

第 74 行：空行。

解释：分隔不同节点类型。

第 75 行：`    if isinstance(node, ast.Call):`

解释：如果节点是函数调用，比如 `sqrt(9)`，就进入下面。

第 76 行：`        if not isinstance(node.func, ast.Name):`

解释：只允许简单函数名调用，不允许复杂调用，比如对象方法。

第 77 行：`            raise ValueError("Only simple function calls are supported")`

解释：复杂函数调用直接报错。

第 78 行：空行。

解释：分隔函数形式校验和函数名校验。

第 79 行：`        func_name = node.func.id`

解释：取出函数名，比如 `sqrt`。

第 80 行：`        if func_name not in FUNCS:`

解释：检查函数名是否在白名单里。

第 81 行：`            raise ValueError(f"Unknown function: {func_name}")`

解释：不在白名单里就报错。

第 82 行：空行。

解释：分隔函数名校验和参数处理。

第 83 行：`        args = [_eval_node(arg) for arg in node.args]`

解释：递归计算函数的每个参数。

第 84 行：`        if node.keywords:`

解释：检查有没有关键字参数，比如 `log(x=10)`。

第 85 行：`            raise ValueError("Keyword arguments are not supported")`

解释：不支持关键字参数。

第 86 行：空行。

解释：分隔参数校验和函数调用。

第 87 行：`        return _ensure_safe_number(FUNCS[func_name](*args))`

解释：调用白名单里的函数，并检查结果是否过大。

第 88 行：空行。

解释：分隔已支持节点和兜底错误。

第 89 行：`    raise ValueError(f"Unsupported expression: {type(node).__name__}")`

解释：如果节点类型不在上面任何一种里，就报错，防止执行危险表达式。

第 90-91 行：空行。

解释：分隔内部求值函数和公开计算函数。

第 92 行：`def calculate(expression: str) -> str:`

解释：定义公开的计算函数，接收表达式字符串，返回字符串结果。

第 93 行：`    if not isinstance(expression, str) or not expression.strip():`

解释：检查表达式必须是非空字符串。

第 94 行：`        return "Error: expression must be a non-empty string"`

解释：如果输入无效，返回错误文本。

第 95 行：空行。

解释：分隔输入校验。

第 96 行：`    if len(expression) > 500:`

解释：如果表达式长度超过 500，就拒绝。

第 97 行：`        return "Error: expression is too long"`

解释：返回表达式过长的错误。

第 98 行：空行。

解释：分隔校验和计算。

第 99 行：`    try:`

解释：尝试解析并计算表达式。

第 100 行：`        tree = ast.parse(expression, mode="eval")`

解释：把表达式字符串解析成 AST。`mode="eval"` 表示只允许一个表达式，不允许完整程序。

第 101 行：`        result = _eval_node(tree)`

解释：递归计算这个 AST。

第 102 行：`        return str(result)`

解释：把计算结果转成字符串返回。

第 103 行：`    except ZeroDivisionError:`

解释：专门捕获除以零错误。

第 104 行：`        return "Error: division by zero"`

解释：返回除以零错误文本。

第 105 行：`    except Exception as exc:`

解释：捕获其他错误。

第 106 行：`        return f"Error: {exc}"`

解释：把错误转换成字符串返回。

## 12. `server/tools/file_io.py`

这个文件实现项目工作区内的文件读取和写入。

第 1 行：`from pathlib import Path`

解释：导入路径处理工具。

第 2-3 行：空行。

解释：分隔导入和常量。

第 4 行：`WORKSPACE_ROOT = Path(__file__).resolve().parents[2]`

解释：计算项目根目录。当前文件在 `server/tools/` 下，往上两级就是项目根目录。

第 5-6 行：空行。

解释：分隔常量和函数。

第 7 行：`def _resolve_path(file_path: str) -> Path:`

解释：定义内部函数，把用户传入的路径转换成安全的绝对路径。

第 8 行：`    if not isinstance(file_path, str) or not file_path.strip():`

解释：检查文件路径必须是非空字符串。

第 9 行：`        raise ValueError("file_path must not be empty")`

解释：路径无效就抛出错误。

第 10 行：空行。

解释：分隔校验和路径转换。

第 11 行：`    path = Path(file_path).expanduser()`

解释：把字符串转换成 `Path` 对象，并展开用户目录符号，比如 `~`。

第 12 行：空行。

解释：分隔路径构造和相对路径处理。

第 13 行：`    if not path.is_absolute():`

解释：判断路径是不是绝对路径。

第 14 行：`        path = WORKSPACE_ROOT / path`

解释：如果是相对路径，就拼到项目根目录下面。

第 15 行：空行。

解释：分隔路径拼接和解析。

第 16 行：`    resolved_path = path.resolve()`

解释：把路径解析成规范绝对路径，会处理 `..`、软链接等。

第 17 行：空行。

解释：分隔解析和安全检查。

第 18 行：`    if not resolved_path.is_relative_to(WORKSPACE_ROOT):`

解释：检查最终路径是否仍然在项目根目录内。

第 19 行：`        raise ValueError("access outside the project workspace is not allowed")`

解释：如果路径跑到项目外面，就抛出错误，阻止越权访问。

第 20 行：空行。

解释：分隔安全检查和返回。

第 21 行：`    return resolved_path`

解释：返回安全的绝对路径。

第 22-23 行：空行。

解释：分隔函数。

第 24 行：`def read_file(file_path: str, encoding: str = "utf-8") -> str:`

解释：定义读文件函数。默认按 UTF-8 编码读取。

第 25 行：`    try:`

解释：开始尝试读取文件。

第 26 行：`        path = _resolve_path(file_path)`

解释：先把路径转换成安全路径。

第 27 行：空行。

解释：分隔路径处理和存在性检查。

第 28 行：`        if not path.exists():`

解释：检查文件是否存在。

第 29 行：`            return f"Error: file not found: {file_path}"`

解释：不存在就返回错误文本。

第 30 行：空行。

解释：分隔检查。

第 31 行：`        if not path.is_file():`

解释：检查路径是不是普通文件。

第 32 行：`            return f"Error: path is not a file: {file_path}"`

解释：如果是文件夹等非文件路径，就返回错误。

第 33 行：空行。

解释：分隔校验和读取。

第 34 行：`        return path.read_text(encoding=encoding)`

解释：读取文件文本并返回。

第 35 行：`    except UnicodeDecodeError:`

解释：捕获文本解码失败错误。

第 36 行：`        return f"Error: failed to decode file with encoding: {encoding}"`

解释：返回解码失败信息。

第 37 行：`    except Exception as exc:`

解释：捕获其他错误。

第 38 行：`        return f"Error: {exc}"`

解释：把错误转换成字符串返回。

第 39-40 行：空行。

解释：分隔读文件和写文件函数。

第 41 行：`def write_file(`

解释：开始定义写文件函数，因为参数较多，所以写成多行。

第 42 行：`    file_path: str, `

解释：第一个参数是文件路径。这里行尾多了一个空格，不影响运行。

第 43 行：`    content: str,`

解释：第二个参数是要写入的文本内容。

第 44 行：`    encoding: str = "utf-8",`

解释：第三个参数是编码，默认 UTF-8。

第 45 行：`    append: bool = False,`

解释：第四个参数表示是否追加写入。默认 `False`，也就是覆盖写入。

第 46 行：`) -> str:`

解释：参数列表结束，函数返回字符串。

第 47 行：`    try:`

解释：开始尝试写文件。

第 48 行：`        path = _resolve_path(file_path)`

解释：先把路径转换成安全路径。

第 49 行：空行。

解释：分隔路径处理和内容校验。

第 50 行：`        if not isinstance(content, str):`

解释：检查要写入的内容必须是字符串。

第 51 行：`            return "Error: content must be a string"`

解释：如果不是字符串，就返回错误。

第 52 行：空行。

解释：分隔校验和目录创建。

第 53 行：`        path.parent.mkdir(parents=True, exist_ok=True)`

解释：确保目标文件所在目录存在。`parents=True` 表示可以创建多级目录，`exist_ok=True` 表示目录已存在也不报错。

第 54 行：空行。

解释：分隔目录创建和写入逻辑。

第 55 行：`        if append:`

解释：如果选择追加写入，就进入下面。

第 56 行：`            with path.open("a", encoding=encoding) as file:`

解释：用追加模式打开文件。`with` 会自动关闭文件。

第 57 行：`                file.write(content)`

解释：把内容写到文件末尾。

第 58 行：`        else:`

解释：如果不是追加，就执行覆盖写入。

第 59 行：`            path.write_text(content, encoding=encoding)`

解释：把内容写入文件，如果文件已存在会覆盖。

第 60 行：空行。

解释：分隔写入和返回信息。

第 61 行：`        action = "appended to" if append else "written to"`

解释：根据是否追加，选择返回信息里的动词。

第 62 行：`        return f"Success: content {action} {path.relative_to(WORKSPACE_ROOT)}"`

解释：返回成功信息，并显示相对项目根目录的路径。

第 63 行：空行。

解释：分隔正常逻辑和异常处理。

第 64 行：`    except Exception as exc:`

解释：捕获写文件过程中出现的所有错误。

第 65 行：`        return f"Error: {exc}"`

解释：把错误转换成字符串返回。

## 13. `server/tools/wiki.py`

这个文件实现维基百科搜索工具。

第 1 行：`import json`

解释：导入 JSON 工具，用来解析维基百科 API 返回的数据。

第 2 行：`import re`

解释：导入正则表达式工具，用来校验语言代码和清理 HTML。

第 3 行：`import urllib.error`

解释：导入 URL 请求错误类型，用来捕获 HTTP 或网络错误。

第 4 行：`import urllib.parse`

解释：导入 URL 编码工具，用来拼查询参数和页面链接。

第 5 行：`import urllib.request`

解释：导入 HTTP 请求工具，用来请求维基百科 API。

第 6 行：`from typing import Any`

解释：导入任意类型 `Any`。

第 7-8 行：空行。

解释：分隔导入和常量。

第 9 行：`USER_AGENT = "Demo-Agent/0.1 (student project)"`

解释：设置请求维基百科时的 User-Agent。网站通常要求程序说明自己是谁。

第 10 行：`DEFAULT_LANGUAGE = "zh"`

解释：默认搜索中文维基百科。

第 11 行：空行。

解释：分隔常量和注释。

第 12 行：`# HTTP Request`

解释：注释，说明下面代码和 HTTP 请求相关。注释不会被 Python 执行。

第 13 行：`# GET/POST `

解释：注释，提到 HTTP 方法。这里实际使用的是 GET 请求。

第 14 行：空行。

解释：分隔注释和函数。

第 15 行：`def _validate_language(language: str) -> str:`

解释：定义语言代码校验函数。

第 16 行：`    if not isinstance(language, str) or not language.strip():`

解释：如果语言不是字符串，或者是空字符串，就进入下面。

第 17 行：`        return DEFAULT_LANGUAGE`

解释：返回默认语言 `zh`。

第 18 行：空行。

解释：分隔空值处理和格式处理。

第 19 行：`    language = language.strip().lower()`

解释：去掉语言代码两边空白，并转成小写。

第 20 行：空行。

解释：分隔格式处理和正则校验。

第 21 行：`    if not re.fullmatch(r"[a-z-]{2,12}", language):`

解释：用正则检查语言代码只能由小写字母和横线组成，长度 2 到 12。

第 22 行：`        raise ValueError("language must look like 'zh', 'en', or 'zh-min-nan'")`

解释：格式不对就抛出错误，并给出示例。

第 23 行：空行。

解释：分隔校验和返回。

第 24 行：`    return language`

解释：返回校验后的语言代码。

第 25-26 行：空行。

解释：分隔函数。

第 27 行：`def _request_json(language: str, params: dict[str, Any]) -> dict[str, Any]:`

解释：定义内部函数，请求维基百科 API 并返回 JSON 字典。

第 28 行：`    language = _validate_language(language)`

解释：先校验语言代码。

第 29 行：`    url = f"https://{language}.wikipedia.org/w/api.php"`

解释：根据语言拼出维基百科 API 地址，比如中文是 `https://zh.wikipedia.org/w/api.php`。

第 30 行：空行。

解释：分隔地址和查询参数。

第 31 行：`    query_string = urllib.parse.urlencode(params)`

解释：把参数字典编码成 URL 查询字符串。

第 32 行：`    request = urllib.request.Request(`

解释：开始创建 HTTP 请求对象。

第 33 行：`        f"{url}?{query_string}",`

解释：把 API 地址和查询字符串拼成完整请求地址。

第 34 行：`        headers={`

解释：开始设置请求头。

第 35 行：`            "User-Agent": USER_AGENT,`

解释：设置 User-Agent。

第 36 行：`            "Accept": "application/json",`

解释：告诉服务器，希望返回 JSON。

第 37 行：`        },`

解释：结束请求头字典。

第 38 行：`    )`

解释：结束创建请求对象。

第 39 行：空行。

解释：分隔请求对象和发送请求。

第 40 行：`    with urllib.request.urlopen(request, timeout=10) as response:`

解释：发送请求，最多等待 10 秒。`with` 会自动关闭响应对象。

第 41 行：`        data = response.read().decode("utf-8")`

解释：读取响应字节，并按 UTF-8 解码成字符串。

第 42 行：空行。

解释：分隔读取和解析。

第 43 行：`    return json.loads(data)`

解释：把 JSON 字符串解析成 Python 字典并返回。

第 44 行：空行。

解释：分隔函数。

第 45 行：`def _clean_text(text: str) -> str:`

解释：定义文本清理函数。

第 46 行：`    text = re.sub(r"<.*?>", "", text)`

解释：用正则删除 HTML 标签。

第 47 行：`    text = text.replace("&quot;", '"')`

解释：把 HTML 实体 `&quot;` 替换成双引号。

第 48 行：`    text = text.replace("&amp;", "&")`

解释：把 `&amp;` 替换成 `&`。

第 49 行：`    text = text.replace("&lt;", "<")`

解释：把 `&lt;` 替换成 `<`。

第 50 行：`    text = text.replace("&gt;", ">")`

解释：把 `&gt;` 替换成 `>`。

第 51 行：`    return " ".join(text.split())`

解释：把多余空白压缩成单个空格，并返回清理后的文本。

第 52-53 行：空行。

解释：分隔函数。

第 54 行：`def _get_page_extract(`

解释：开始定义内部函数，用来获取某个页面的摘要。

第 55 行：`    title: str,`

解释：参数 `title` 是页面标题。

第 56 行：`    language: str = DEFAULT_LANGUAGE,`

解释：参数 `language` 是语言，默认中文。

第 57 行：`    sentences: int = 2,`

解释：参数 `sentences` 是摘要句数，默认 2 句。

第 58 行：`) -> str:`

解释：参数列表结束，返回字符串。

第 59 行：`    data = _request_json(`

解释：调用维基百科 API 获取页面摘要。

第 60 行：`        language,`

解释：传入语言。

第 61 行：`        {`

解释：开始写 API 参数字典。

第 62 行：`            "action": "query",`

解释：维基百科 API 动作是查询。

第 63 行：`            "format": "json",`

解释：要求返回 JSON。

第 64 行：`            "prop": "extracts",`

解释：要求返回页面摘要。

第 65 行：`            "exintro": "1",`

解释：只取页面开头摘要。

第 66 行：`            "explaintext": "1",`

解释：要求摘要是纯文本，不要 HTML。

第 67 行：`            "exsentences": max(1, sentences),`

解释：设置摘要句数，至少 1 句。

第 68 行：`            "titles": title,`

解释：传入要查询的页面标题。

第 69 行：`            "redirects": "1",`

解释：允许维基百科自动处理重定向页面。

第 70 行：`            "formatversion": "2",`

解释：使用版本 2 的返回格式，结构更简单。

第 71 行：`        },`

解释：结束参数字典。

第 72 行：`    )`

解释：结束 `_request_json(...)` 调用。

第 73 行：空行。

解释：分隔请求和结果提取。

第 74 行：`    pages = data.get("query", {}).get("pages", [])`

解释：从返回数据中取页面列表。如果中间字段不存在，就用默认空值。

第 75 行：`    if not pages:`

解释：如果没有页面结果，就进入下面。

第 76 行：`        return ""`

解释：没有摘要就返回空字符串。

第 77 行：空行。

解释：分隔空结果和正常结果。

第 78 行：`    page = pages[0]`

解释：取第一个页面结果。

第 79 行：`    return _clean_text(page.get("extract", ""))`

解释：取页面摘要字段，清理文本后返回。

第 80-81 行：空行。

解释：分隔内部函数和公开搜索函数。

第 82 行：`def wiki_search(`

解释：开始定义公开的维基百科搜索函数。

第 83 行：`    query: str,`

解释：第一个参数是搜索关键词或问题。

第 84 行：`    language: str = DEFAULT_LANGUAGE,`

解释：语言默认是中文。

第 85 行：`    limit: int = 3,`

解释：默认返回 3 条结果。

第 86 行：`    sentences: int = 2,`

解释：每条摘要默认取 2 句。

第 87 行：`) -> str:`

解释：参数结束，返回字符串。

第 88 行：`    """Search Wikipedia and return short text results."""`

解释：函数文档字符串，说明这个函数搜索维基百科并返回短文本结果。

第 89 行：`    if not isinstance(query, str) or not query.strip():`

解释：检查搜索内容必须是非空字符串。

第 90 行：`        return "Error: query must be a non-empty string"`

解释：如果搜索内容无效，就返回错误。

第 91 行：空行。

解释：分隔输入校验和主体逻辑。

第 92 行：`    try:`

解释：开始尝试搜索，后面统一捕获错误。

第 93 行：`        language = _validate_language(language)`

解释：校验语言代码。

第 94 行：`        limit = max(1, min(int(limit), 5))`

解释：把结果数量限制在 1 到 5 之间。

第 95 行：`        sentences = max(1, min(int(sentences), 5))`

解释：把摘要句数限制在 1 到 5 之间。

第 96 行：空行。

解释：分隔参数处理和搜索请求。

第 97 行：`        data = _request_json(`

解释：调用维基百科 API 进行搜索。

第 98 行：`            language,`

解释：传入语言。

第 99 行：`            {`

解释：开始写搜索 API 参数。

第 100 行：`                "action": "query",`

解释：API 动作是查询。

第 101 行：`                "format": "json",`

解释：返回 JSON。

第 102 行：`                "list": "search",`

解释：查询内容是搜索列表。

第 103 行：`                "srsearch": query.strip(),`

解释：搜索关键词是用户输入去掉首尾空白后的内容。

第 104 行：`                "srlimit": limit,`

解释：搜索结果数量。

第 105 行：`                "utf8": "1",`

解释：告诉 API 使用 UTF-8。

第 106 行：`            },`

解释：结束参数字典。

第 107 行：`        )`

解释：结束搜索请求调用。

第 108 行：空行。

解释：分隔请求和结果处理。

第 109 行：`        results = data.get("query", {}).get("search", [])`

解释：从返回数据中取搜索结果列表。

第 110 行：`        if not results:`

解释：如果没有搜索结果，就进入下面。

第 111 行：`            return f"No Wikipedia results found for: {query}"`

解释：返回没有结果的提示。

第 112 行：空行。

解释：分隔无结果和有结果处理。

第 113 行：`        lines = []`

解释：创建空列表，用来收集每条结果的文本。

第 114 行：`        for index, item in enumerate(results, start=1):`

解释：遍历搜索结果，同时生成从 1 开始的序号。

第 115 行：`            title = item.get("title", "")`

解释：取结果标题。

第 116 行：`            snippet = _clean_text(item.get("snippet", ""))`

解释：取搜索片段，并清理 HTML。

第 117 行：`            extract = _get_page_extract(title, language=language, sentences=sentences)`

解释：根据标题再请求页面摘要。

第 118 行：空行。

解释：分隔摘要获取和摘要选择。

第 119 行：`            if extract:`

解释：如果页面摘要不为空，就进入下面。

第 120 行：`                summary = extract`

解释：优先使用页面摘要。

第 121 行：`            else:`

解释：如果页面摘要为空，就使用搜索片段。

第 122 行：`                summary = snippet`

解释：把搜索片段作为摘要。

第 123 行：空行。

解释：分隔摘要选择和链接生成。

第 124 行：`            page_url = (`

解释：开始拼接页面 URL。

第 125 行：`                f"https://{language}.wikipedia.org/wiki/"`

解释：URL 前半部分，包含语言子域名。

第 126 行：`                f"{urllib.parse.quote(title.replace(' ', '_'))}"`

解释：把标题里的空格换成下划线，再进行 URL 编码。

第 127 行：`            )`

解释：结束 URL 拼接。

第 128 行：空行。

解释：分隔链接生成和结果文本生成。

第 129 行：`            lines.append(`

解释：把当前结果的文本追加到列表。

第 130 行：`                f"{index}. {title}\n"`

解释：第一行写序号和标题，并换行。

第 131 行：`                f"Summary: {summary}\n"`

解释：第二行写摘要，并换行。

第 132 行：`                f"URL: {page_url}"`

解释：第三行写维基百科页面链接。

第 133 行：`            )`

解释：结束追加结果文本。

第 134 行：空行。

解释：分隔循环体和最终返回。

第 135 行：`        return "\n\n".join(lines)`

解释：把多条结果用空行连接起来，作为最终字符串返回。

第 136 行：空行。

解释：分隔正常逻辑和错误处理。

第 137 行：`    except urllib.error.HTTPError as exc:`

解释：捕获 HTTP 错误，比如 404、500。

第 138 行：`        return f"Error: Wikipedia HTTP error {exc.code}"`

解释：返回 HTTP 错误码。

第 139 行：`    except urllib.error.URLError as exc:`

解释：捕获网络连接错误。

第 140 行：`        return f"Error: failed to connect to Wikipedia: {exc.reason}"`

解释：返回连接失败原因。

第 141 行：`    except TimeoutError:`

解释：捕获请求超时。

第 142 行：`        return "Error: Wikipedia request timed out"`

解释：返回请求超时错误。

第 143 行：`    except Exception as exc:`

解释：捕获其他所有错误。

第 144 行：`        return f"Error: {exc}"`

解释：把错误转换成字符串返回。

## 14. 后端整体运行流程

1. 用户执行 `python main.py`。
2. `main.py` 调用 `run.py` 里的 `main()`。
3. `run.py` 启动 FastAPI，也可能打开 pywebview 桌面窗口。
4. 浏览器或桌面窗口访问 `server/app.py` 提供的接口。
5. 用户发消息到 `/api/chat`。
6. `app.py` 找到或创建一个 `ChatSession`。
7. `ChatSession` 里的 `Agent` 把用户消息加入上下文。
8. `Agent` 调用模型，要求模型只返回 JSON。
9. 如果模型返回 `action`，后端用 `registry.py` 找到工具并执行。
10. 工具结果通过 `build_observation_message()` 写回上下文。
11. Agent 继续调用模型，直到模型返回 `final`。
12. `/api/chat` 把最终答案、工具轨迹、会话 ID 返回给前端。

