# agent/executor.py
from agent import state
from agent.state import State
from agent.tools import list_dir, read_file, write_file, run_command

tool_map = {
    "list_dir": list_dir.list_dir,
    "read_file": read_file.read_file,
    "write_file": write_file.write_file,
    "run_command": run_command.run_command,
}

def executor(state: State) -> None:
    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)

    while current_step < len(plan):
        task = plan[current_step]
        tool_name = task["tool"]
        args = task.get("args", {})

        # 关键新增
        if tool_name == "write_file":
            if args.get("content") == "<read_file返回的内容>":
                args["content"] = state["observation"]

        if "filepath" in args:
            args["path"] = args.pop("filepath")

        if tool_name in tool_map:
            result = tool_map[tool_name](**args)

            state["observation"] = result
            state["history"].append(result)
        else:
            state["observation"] = f"未知工具 {tool_name}"

        current_step += 1
        state["current_step"] = current_step

    state["result"] = "任务执行完成"