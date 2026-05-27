from pathlib import Path


WORKSPACE_ROOT = Path(__file__).resolve().parents[2] # cur_dir


def _resolve_path(file_path: str) -> Path:
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("file_path must not be empty")

    path = Path(file_path).expanduser()

    if not path.is_absolute():
        path = WORKSPACE_ROOT / path

    resolved_path = path.resolve()

    # 格式化路径，确保在不同平台上都能正确处理路径分隔符等问题，确保一定得到正确的绝对路径

    if not resolved_path.is_relative_to(WORKSPACE_ROOT):
        raise ValueError("access outside the project workspace is not allowed")

    return resolved_path

# 函数定义标识
def read_file(file_path: str, encoding: str = "utf-8") -> str:
    try:
        path = _resolve_path(file_path)

        if not path.exists():
            return f"Error: file not found: {file_path}"

        if not path.is_file():
            return f"Error: path is not a file: {file_path}"

        return path.read_text(encoding=encoding)
    # TODO: 处理大文件读取，避免一次性加载到内存中，可以考虑分块读取并返回迭代器或者流式读取
    # buffer read
    
    # 文件内容 return

    # TODO: 文件编码自适应，可以尝试使用 chardet 库来检测文件编码，或者提供一个工具函数让用户先检测编码再读取文件
    except UnicodeDecodeError:
        return f"Error: failed to decode file with encoding: {encoding}"
    except Exception as exc:
        return f"Error: {exc}"
    
    # catch(Exception e)


def write_file(
    file_path: str, 
    content: str,
    encoding: str = "utf-8",
    append: bool = False,
) -> str:
    try:
        path = _resolve_path(file_path)

        if not isinstance(content, str):
            return "Error: content must be a string"

        path.parent.mkdir(parents=True, exist_ok=True)

        if append:
            with path.open("a", encoding=encoding) as file:
                file.write(content)
        else:
            path.write_text(content, encoding=encoding)

        action = "appended to" if append else "written to"
        return f"Success: content {action} {path.relative_to(WORKSPACE_ROOT)}"

    except Exception as exc:
        return f"Error: {exc}"