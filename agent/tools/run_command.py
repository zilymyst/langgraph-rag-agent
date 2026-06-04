# agent/tools/run_command.py
import subprocess

ALLOWED_COMMANDS = ["python", "git status", "dir", "ls"]

def run_command(command: str) -> str:
    if not any(command.startswith(cmd) for cmd in ALLOWED_COMMANDS):
        return f"命令不允许: {command}"
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.stdout or result.stderr
    except Exception as e:
        return str(e)