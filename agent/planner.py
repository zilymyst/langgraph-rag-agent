# agent/planner.py
import json
from agent.state import State
from litellm import completion

def planner(state: State) -> None:
    """
    使用 LiteLLM 根据用户任务生成 plan 并写入 state['plan']
    特点：
    - 多步任务支持
    - write_file 的 content 会用上一轮 observation 替换占位符
    - 查看目录任务优先 list_dir
    """
    task = state.get("task", "")

    prompt = f"""
你是一个 Agent Planner。

可用工具：
1. list_dir
参数:
{{"path":"目录路径"}}
2. read_file
参数:
{{"path":"文件路径"}}
3. write_file
参数:
{{"path":"文件路径","content":"文件内容"}}
4. run_command
参数:
{{"command":"命令"}}

要求：
- 优先使用高层安全工具(list_dir/read_file/write_file)，只有必要时才用 run_command
- 输出必须是纯 JSON plan
- 多步任务按顺序拆解
- write_file 的 content 可以使用 "<read_file返回的内容>" 占位符

示例 plan:
[
  {{"tool":"list_dir","args":{{"path":"./workspace"}}}},
  {{"tool":"read_file","args":{{"path":"./workspace/test.txt"}}}},
  {{"tool":"write_file","args":{{"path":"./workspace/copy.txt","content":"<read_file返回的内容>"}}}}
]

用户任务:
{task}
"""

    try:
        response = completion(
            model="deepseek/deepseek-chat",
            messages=[{"role":"user","content":prompt}]
        )

        plan_json = response.choices[0].message.content.strip()
        # 去掉可能的 ```json ``` 标签
        if plan_json.startswith("```json"):
            plan_json = plan_json[7:]
        if plan_json.startswith("```"):
            plan_json = plan_json[3:]
        if plan_json.endswith("```"):
            plan_json = plan_json[:-3]
        plan_json = plan_json.strip()

        plan = json.loads(plan_json)

    except Exception as e:
        # 出错使用默认 plan
        plan = [{"tool": "list_dir", "args": {"path": "./workspace"}}]
        print(f"Planner LLM 出错，使用默认 plan: {e}")

    state["plan"] = plan
    state["current_step"] = 0