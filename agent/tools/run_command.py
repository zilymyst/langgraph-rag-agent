import subprocess
from security.audit import write_audit
from security.resource_limit import run_with_limits

SAFE_COMMANDS = {
    "dir": "workspace",
}

# 危险字符和关键词
DANGEROUS_CHARS = ["|", ">", "<", "&", ";", "`", "$"]
DANGEROUS_KEYWORDS = ["del", "format", "rm", "curl", "wget", "powershell", "cmd", "copy", "move", "rmdir"]

def run_command(command: str, workspace: str = ""):
    cmd_name = command.split()[0]

    # 检查危险字符（管道、重定向等）
    for char in DANGEROUS_CHARS:
        if char in command:
            write_audit("run_command", command, False, f"dangerous char: {char}")
            return f"命令不允许执行，原因：包含危险字符 '{char}'"

    # 检查危险关键词
    for keyword in DANGEROUS_KEYWORDS:
        if keyword in command.lower():
            write_audit("run_command", command, False, f"dangerous keyword: {keyword}")
            return f"命令不允许执行，原因：包含危险关键词 '{keyword}'"

    # 检查白名单
    if cmd_name not in SAFE_COMMANDS:
        write_audit("run_command", command, False, "command not allowed: " + cmd_name)
        return f"命令 {cmd_name} 不允许执行，原因：不在命令白名单中"

    if cmd_name == "dir":
        ws = workspace if workspace else "workspace"
        command = f'dir "{ws}"'

    # 使用资源限制执行命令（监控 CPU / 内存 / 超时）
    result, violation = run_with_limits(command, timeout=10)

    if violation:
        write_audit("run_command", command, False, "resource limit: " + violation)
        return f"命令被终止，原因：{violation}"

    write_audit("run_command", command, True, "allowed command")
    return result