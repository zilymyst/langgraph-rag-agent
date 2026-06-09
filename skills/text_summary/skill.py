def run(file_path):
    """生成文件前200字符摘要"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:200] + "..." if len(content) > 200 else content
    except FileNotFoundError:
        return f"文件不存在: {file_path}"