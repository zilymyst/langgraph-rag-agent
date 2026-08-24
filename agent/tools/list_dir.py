import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.path_guard import check_path, BLOCKED_FILES

def list_dir(path: str = ".", workspace: str = "") -> str:
    result = check_path(path, tool="list_dir", workspace=workspace)
    if not result["ok"]:
        return result["error"]

    try:
        names = os.listdir(result["path"])
        safe_names = []

        for name in names:
            if name in BLOCKED_FILES:
                safe_names.append("[blocked sensitive file]")
            else:
                safe_names.append(name)

        return "\n".join(safe_names)
    except Exception as e:
        return f"读取目录失败: {e}"