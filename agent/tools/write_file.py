import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.path_guard import check_path

MAX_FILE_SIZE = 10 * 1024 * 1024  # 单文件最大 10MB
MAX_WORKSPACE_SIZE = 100 * 1024 * 1024  # workspace 总大小最大 100MB

def get_workspace_size(ws: str) -> int:
    total = 0
    for dirpath, _, filenames in os.walk(ws):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            try:
                total += os.path.getsize(fp)
            except OSError:
                pass
    return total

def write_file(path: str, content: str, workspace: str = ""):
    result = check_path(path, tool="write_file", workspace=workspace)
    if not result["ok"]:
        return result["error"]

    abs_path = result["path"]
    content_size = len(content.encode("utf-8"))

    # 单文件大小检查
    if content_size > MAX_FILE_SIZE:
        size_mb = round(content_size / 1024 / 1024, 2)
        return f"写入失败：文件大小 {size_mb}MB 超过限制 {MAX_FILE_SIZE//1024//1024}MB"

    # workspace 总大小检查
    ws = workspace or result.get("workspace", "")
    if ws and os.path.isdir(ws):
        current_size = get_workspace_size(ws)
        old_size = os.path.getsize(abs_path) if os.path.exists(abs_path) else 0
        new_size = current_size - old_size + content_size
        if new_size > MAX_WORKSPACE_SIZE:
            limit_mb = MAX_WORKSPACE_SIZE // 1024 // 1024
            return f"写入失败：workspace 总大小将超过限制 {limit_mb}MB"

    file_exists = os.path.exists(abs_path)

    try:
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        if file_exists:
            return f"文件已存在，已覆盖: {path}"
        return f"写入成功: {path}"
    except Exception as e:
        return f"写入失败: {e}"