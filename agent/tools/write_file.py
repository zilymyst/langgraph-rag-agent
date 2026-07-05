import os
print("当前工作目录:", os.getcwd())

def write_file(path: str, content: str):
    # 直接用项目根目录下的 workspace
    base_dir = os.path.abspath("./workspace")
    abs_path = os.path.abspath(path)

    if not abs_path.startswith(base_dir):
        return "目录限制，无法写入"

    try:
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"写入成功: {path}"
    except Exception as e:
        return f"写入失败: {e}"