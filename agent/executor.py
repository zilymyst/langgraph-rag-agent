# executor.py
from agent.state import State
from agent.tools import list_dir, read_file, write_file, run_command

# 工具映射
tool_map = {
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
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

        # write_file 占位符替换
        if tool_name == "write_file":
            if args.get("content") == "<read_file返回的内容>":
                args["content"] = state["observation"]

        # filepath -> path 兼容
        if "filepath" in args:
            args["path"] = args.pop("filepath")

        # 执行工具
        if tool_name in tool_map:
            try:
                # ✅ 新增：打印当前执行工具
                print(f"\n[Executor] Step {current_step+1}: 执行工具 -> {tool_name}")
                print(f"[Executor] 参数: {args}")
                result = tool_map[tool_name](**args)
                print(f"[Observation] {result}\n")

                
                state["observation"] = result

                # 结构化保存历史
                state["history"].append({
                    "step": current_step + 1,
                    "tool": tool_name,
                    "args": args,
                    "result": result
                })
                
            except Exception as e:
                state["observation"] = f"{tool_name}执行异常: {e}"
                state["history"].append({
                    "step": current_step + 1,
                    "tool": tool_name,
                    "args": args,
                    "result": state["observation"]
                })
        else:
            state["observation"] = f"未知工具 {tool_name}"
            state["history"].append({
                "step": current_step + 1,
                "tool": tool_name,
                "args": args,
                "result": state["observation"]
            })

        current_step += 1
        state["current_step"] = current_step

    # 最终结果
    state["result"] = "任务执行完成"