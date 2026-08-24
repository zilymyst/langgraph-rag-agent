import time
from agent.state import State
from agent.tools import list_dir, read_file, write_file, run_command, browser
from security.approval import need_approval, ask_approval
from security.trace import trace_step

tool_map = {
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
    "browser": browser,
}

# 死循环检测阈值
MAX_REPEAT = 3  # 同一个工具+参数连续重复3次，判定为死循环

def executor(state: State, trace_id: str = "") -> None:
    plan = state.get("plan", [])
    current_step = state.get("current_step", 0)
    step_num = 0

    # 死循环检测：记录上一次执行的工具+参数
    last_call = None  # (tool_name, args_str)
    repeat_count = 0

    while current_step < len(plan):
        task = plan[current_step]
        tool_name = task.get("tool", task.get("function", ""))
        args = task.get("args", task.get("params", {}))
        step_num += 1

        # 替换 {{observation}} 占位符
        for key, val in args.items():
            if isinstance(val, str) and "{{observation}}" in val:
                args[key] = val.replace("{{observation}}", state.get("observation", ""))

        # 死循环检测
        current_call = (tool_name, str(sorted(args.items())))
        if current_call == last_call:
            repeat_count += 1
            if repeat_count >= MAX_REPEAT:
                result = f"检测到死循环：{tool_name} 连续重复 {repeat_count} 次，已终止执行"
                print(f"\n⚠️ {result}")
                state["observation"] = result
                state["history"].append(result)
                if trace_id:
                    trace_step(trace_id, step_num, tool_name, args, result, 0)
                break
        else:
            repeat_count = 0
        last_call = current_call

        # 工具不存在
        if tool_name not in tool_map:
            result = f"错误：未知工具 '{tool_name}'，可用工具: {list(tool_map.keys())}"
            state["observation"] = result
            state["history"].append(result)
            if trace_id:
                trace_step(trace_id, step_num, tool_name, args, result, 0)
            current_step += 1
            state["current_step"] = current_step
            continue

        # 审批
        if need_approval(tool_name):
            if not ask_approval(tool_name, args):
                result = "用户拒绝执行"
                state["observation"] = result
                state["history"].append(result)
                if trace_id:
                    trace_step(trace_id, step_num, tool_name, args, result, 0)
                current_step += 1
                state["current_step"] = current_step
                continue

        # 执行工具
        start_time = time.time()
        try:
            # 注入 workspace 参数（如果工具支持）
            tool_args = dict(args)
            workspace = state.get("workspace", "")
            if workspace:
                tool_args["workspace"] = workspace
            result = tool_map[tool_name](**tool_args)
        except Exception as e:
            result = f"工具执行失败: {tool_name} - {e}"
        duration = time.time() - start_time

        state["observation"] = result
        state["history"].append(result)
        if trace_id:
            trace_step(trace_id, step_num, tool_name, args, result, duration)
        current_step += 1
        state["current_step"] = current_step

    state["result"] = ""