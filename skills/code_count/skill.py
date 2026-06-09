def run(file_path):
    """统计文件总行数"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        return f"总行数: {len(lines)}"
    except FileNotFoundError:
        return f"文件不存在: {file_path}"