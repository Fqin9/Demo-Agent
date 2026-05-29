from __future__ import annotations

import argparse
import socket
import sys
import threading # 后台线程启动FastAPI
import time # 做超时判断
import urllib.request

# 找到一个可用的端口
def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])

# 等待服务器启动完成
def _wait_until_ready(url: str, timeout: float = 20) -> None:
    deadline = time.time() + timeout
    last_error: Exception | None = None

    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/api/health", timeout=1) as response:
                if response.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001 - startup polling should be forgiving
            last_error = exc
        time.sleep(0.2)

    #抛出运行时错误
    raise RuntimeError(f"Server did not become ready: {last_error}")

# 启动服务器后端
def _run_server(host: str, port: int) -> None:
    import uvicorn

    uvicorn.run(
        "server.app:app",
        host=host,
        port=port,
        log_level="info",
        reload=False,
    )

# 解析命令行参数，启动服务器线程，并打开webview窗口
def main() -> None:    
    parser = argparse.ArgumentParser(description="Start Demo-Agent.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=0)
    
    # 命令行开关
    parser.add_argument(
        "--web",
        action="store_true",
        help="Run only the local web server without opening a desktop window.",
    )
    args = parser.parse_args()

    port = args.port or _free_port()
    url = f"http://{args.host}:{port}"

    if args.web:
        _run_server(args.host, port)
        return

    thread = threading.Thread(
        target=_run_server,
        args=(args.host, port),
        daemon=True,
        name="demo-agent-api",
    )
    thread.start()
    _wait_until_ready(url)

    try:
        import webview
    except ImportError:
        print("pywebview is not installed. The web UI is available at:", url)
        thread.join()
        return

    webview.create_window(
        "Demo Agent",
        url,
        width=1180,
        height=760,
        min_size=(980, 640),
        text_select=True,
    )
    webview.start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
