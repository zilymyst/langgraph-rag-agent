# executor.py
from agent.state import State
from agent.tools import list_dir, read_file, write_file, run_command
from agent.tools import list_dir, read_file, write_file, run_command, browser 

# 工具映射
tool_map = {
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
    "browser": browser,
}

def executor(state: State) -> None:
    """
    根据 state['plan'] 执行任务，支持结构化 History 记录
    """
    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)

    while current_step < len(plan):
        task = plan[current_step]
        tool_name = task["tool"]
        args = task.get("args", {})

        # 如果是 run_command，加审批机制
        if tool_name == "run_command":

            try:
                  confirm = input(
                      f"\n[审批] 是否执行命令: {args['command']} ? (y/n): "
        ).strip().lower()

            except (KeyboardInterrupt, EOFError):
                   print("\n[审批] 输入异常，默认拒绝执行")
                   confirm = "n"

            if confirm != "y":
                result = "用户拒绝执行命令"
            else:
                result = tool_map[tool_name](**args)
        else:
            result = tool_map[tool_name](**args)

        # 更新状态
        state["observation"] = result
        state["history"].append(result)

        current_step += 1
        state["current_step"] = current_step

    # 最终结果示例
    state["result"] = "任务执行完成"