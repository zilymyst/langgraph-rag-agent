import json
from agent.state import State
from litellm import completion

def planner(state: State) -> None:
    task = state.get("task", "")

    prompt = f"""根据用户任务，生成所有需要的工具调用步骤，输出一个JSON数组。

可用工具:
- list_dir: 列出目录, 参数: {{"path":"目录路径"}}
- read_file: 读取文件, 参数: {{"path":"文件路径"}}
- write_file: 写入文件, 参数: {{"path":"文件路径","content":"文件内容"}}
- run_command: 执行命令, 参数: {{"command":"命令"}}

重要规则:
- 如果write_file的内容需要从read_file获取，content写为"{{{{observation}}}}"
- 每个步骤必须用"tool"和"args"作为键名
- 只输出JSON数组，不要输出其他文字

用户任务: {task}"""

    try:
        response = completion(
            model="deepseek/deepseek-chat",
            messages=[
                {"role": "system", "content": "只输出JSON数组。"},
                {"role": "user", "content": prompt}
            ],
            timeout=30
        )

        plan_json = response.choices[0].message.content.strip()
        print("📋 LLM 原始返回:", plan_json)

        start = plan_json.find("[")
        end = plan_json.rfind("]")
        if start != -1 and end != -1:
            plan_json = plan_json[start:end + 1]

        plan = json.loads(plan_json)

    except Exception as e:
        print(f"⚠️ Planner 出错: {e}")
        plan = []

    state["plan"] = plan
    state["current_step"] = 0