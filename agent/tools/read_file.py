import os

def read_file(path: str):
    base_dir = "./workspace"
    abs_path = os.path.abspath(path)

    if not abs_path.startswith(os.path.abspath(base_dir)):
        return "目录限制，无法读取"

    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"读取失败: {e}"