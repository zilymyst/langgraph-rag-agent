import os
from security.audit import write_audit

WORKSPACE = os.path.abspath("./workspace")

BLOCKED_FILES = {
    ".env",
    "id_rsa",
    "id_rsa.pub",
    "secrets.json",
    "config.json",
}

def check_path(path: str, tool: str = ""):
    abs_path = os.path.abspath(path)

    if not abs_path.startswith(WORKSPACE):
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