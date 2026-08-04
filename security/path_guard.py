import os
from security.audit import write_audit

# 默认 workspace（向后兼容）
WORKSPACE = os.path.abspath("./workspace")

BLOCKED_FILES = {
    ".env",
    "id_rsa",
    "id_rsa.pub",
    "secrets.json",
    "config.json",
}

def check_path(path: str, tool: str = "", workspace: str = ""):
    """检查路径安全性，支持自定义 workspace"""
    abs_path = os.path.abspath(path)
    ws = workspace if workspace else WORKSPACE

    if not abs_path.startswith(ws):
        if tool:
            write_audit(tool, path, False, "path outside workspace")
        return {"ok": False, "error": "路径不在 workspace 内"}

    filename = os.path.basename(abs_path)
    if filename in BLOCKED_FILES:
        if tool:
            write_audit(tool, path, False, "blocked sensitive file: " + filename)
        return {"ok": False, "error": "禁止访问敏感文件：" + filename}

    if tool:
        write_audit(tool, path, True, "allowed")
    return {"ok": True, "path": abs_path}