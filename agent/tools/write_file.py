# agent/tools/write_file.py
WORKSPACE_DIR = "./workspace"

def write_file(path: str, content: str) -> str:
    if not path.startswith(WORKSPACE_DIR):
        return "目录限制，无法写入"
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"写入成功: {path}"
    except Exception as e:
        return str(e)