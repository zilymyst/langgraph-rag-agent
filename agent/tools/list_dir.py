# agent/tools/list_dir.py
import os

WORKSPACE_DIR = os.path.abspath("./workspace")

def list_dir(path: str) -> str:
    path = os.path.abspath(path)
    if not path.startswith(WORKSPACE_DIR):
        return "目录限制，无法访问"
    try:
        return "\n".join(os.listdir(path))
    except Exception as e:
        return str(e)