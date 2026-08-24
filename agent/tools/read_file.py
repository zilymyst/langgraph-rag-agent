import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.path_guard import check_path

def read_file(path: str, workspace: str = ""):
    result = check_path(path, tool="read_file", workspace=workspace)
    if not result["ok"]:
        return result["error"]

    try:
        with open(result["path"], "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"读取失败: {e}"