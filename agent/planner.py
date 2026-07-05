# agent/planner.py
import json
import os
from agent.state import State
from litellm import completion

def planner(state: State) -> None:
    task = state.get("task", "")

    prompt = f"""
你是一个 Agent Planner。用户给你一个任务,你需要拆解成工具调用序列。

可用工具（按优先级排序）：
1. browser - 打开浏览器访问网页
   参数格式: {{"action": "goto", "url": "网页地址"}}
   示例: {{"tool":"browser","args":{{"action":"goto","url":"https://example.com"}}}}
   注意：action 必填，目前只支持 goto

示例输出（搜索人工智能）：
[
  {{"tool":"browser","args":{{"action":"goto","url":"https://duckduckgo.com/?q=人工智能"}}}},
  {{"tool":"browser","args":{{"action":"screenshot","path":"result.png"}}}}
]
2. list_dir - 列出目录
   参数: {{"path":"目录路径"}}

3. read_file - 读取文件
   参数: {{"path":"文件路径"}}

4. write_file - 写入文件
   参数: {{"path":"文件路径","content":"文件内容"}}

5. run_command - 执行系统命令（仅在绝对必要时使用，不要用来打开网页）
   参数: {{"command":"命令"}}

规则：
- 用户要打开网页 → 必须用 browser,绝对不能用 run_command
- 用户要查看文件 → 用 read_file 或 list_dir
- 用户要创建文件 → 用 write_file
- 输出必须是纯 JSON 数组

用户任务: {task}

示例输出：
[{{"tool":"browser","args":{{"url":"https://example.com"}}}}]
"""

    
    try:
        response = completion(
            model="deepseek/deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            timeout=30
        )

        plan_json = response.choices[0].message.content.strip()
        print("📋 LLM 原始返回:", plan_json)

        if plan_json.startswith("```json"):
            plan_json = plan_json[7:]
        if plan_json.startswith("```"):
            plan_json = plan_json[3:]
        if plan_json.endswith("```"):
            plan_json = plan_json[:-3]
        plan_json = plan_json.strip()

        plan = json.loads(plan_json)

    except Exception as e:
        print(f"⚠️ Planner 出错: {e}")
        plan = [{"tool": "list_dir", "args": {"path": "./workspace"}}]

    state["plan"] = plan
    state["current_step"] = 0