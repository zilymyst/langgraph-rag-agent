import subprocess
from security.audit import write_audit

SAFE_COMMANDS = {
    "dir": "workspace",
}

# 危险字符和关键词
DANGEROUS_CHARS = ["|", ">", "<", "&", ";", "`", "$"]
DANGEROUS_KEYWORDS = ["del", "format", "rm", "curl", "wget", "powershell", "cmd", "copy", "move", "rmdir"]

def run_command(command: str):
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
        command = "dir workspace"

    try:
        result = subprocess.check_output(command, shell=True, text=True)
        write_audit("run_command", command, True, "allowed command")
        return result.strip()
    except Exception as e:
        write_audit("run_command", command, False, "execution failed: " + str(e))
        return f"执行失败: {e}"