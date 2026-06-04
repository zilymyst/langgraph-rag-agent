import os
WORKSPACE_DIR = os.path.abspath("./workspace")

def read_file(path: str) -> str:
    path = os.path.abspath(path)
    if not path.startswith(WORKSPACE_DIR):
        return "目录限制，无法访问"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return str(e)