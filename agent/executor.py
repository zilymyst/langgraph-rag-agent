from agent.state import State
from agent.tools import list_dir, read_file, write_file, run_command, browser
from security.approval import need_approval, ask_approval

tool_map = {
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
    "browser": browser,
}

def executor(state: State) -> None:
    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)

    while current_step < len(plan):
        task = plan[current_step]
        tool_name = task.get("tool", task.get("function", ""))
        args = task.get("args", task.get("params", {}))

        # 替换 {{observation}} 占位符
        for key, val in args.items():
            if isinstance(val, str) and "{{observation}}" in val:
                args[key] = val.replace("{{observation}}", state.get("observation", ""))

        if need_approval(tool_name):
            if not ask_approval(tool_name, args):
                result = "用户拒绝执行"
                state["observation"] = result
                state["history"].append(result)
                current_step += 1
                state["current_step"] = current_step
                continue

        result = tool_map[tool_name](**args)
        state["observation"] = result
        state["history"].append(result)
        current_step += 1
        state["current_step"] = current_step

    state["result"] = ""