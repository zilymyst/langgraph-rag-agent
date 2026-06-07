import subprocess

# 允许的命令列表（简单示例，可扩展）
SAFE_COMMANDS = {
    "dir": "workspace",
    "ls": "workspace"
}
def run_command(command: str):
    cmd_name = command.split()[0]
    if cmd_name not in SAFE_COMMANDS:
        return f"命令 {cmd_name} 不允许执行"
    if cmd_name == "dir":
         command = "dir workspace"

    try:
        result = subprocess.check_output(command, shell=True, text=True)
        return result.strip()
    except Exception as e:
        return f"执行失败: {e}"