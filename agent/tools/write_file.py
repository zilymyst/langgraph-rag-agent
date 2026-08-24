import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.path_guard import check_path

def write_file(path: str, content: str, workspace: str = ""):
    result = check_path(path, tool="write_file", workspace=workspace)
    if not result["ok"]:
        return result["error"]

    try:
        os.makedirs(os.path.dirname(result["path"]), exist_ok=True)
        with open(result["path"], "w", encoding="utf-8") as f:
            f.write(content)
        return f"写入成功: {path}"
    except Exception as e:
        return f"写入失败: {e}"