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
    ws = workspace if workspace else WORKSPACE

    # "workspace" 或 "." 表示 workspace 根目录
    if path in ("workspace", ".", "./", "workspace_default"):
        path = ws
    elif not os.path.isabs(path):
        path = os.path.join(ws, path)
    abs_path = os.path.abspath(path)

    if not abs_path.startswith(os.path.abspath(ws)):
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