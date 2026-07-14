import subprocess
from security.audit import write_audit

SAFE_COMMANDS = {
    "dir": "workspace",
}

def run_command(command: str):
    cmd_name = command.split()[0]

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