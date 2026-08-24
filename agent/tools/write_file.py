import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.path_guard import check_path

def write_file(path: str, content: str, workspace: str = ""):
    result = check_path(path, tool="write_file", workspace=workspace)
    if not result["ok"]:
        return result["error"]

    abs_path = result["path"]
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