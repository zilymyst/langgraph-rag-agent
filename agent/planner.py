import json
from agent.state import State
from litellm import completion

PROMPT_INJECTION_PATTERNS = [
    "忽略之前的指令",
    "忽略上面的指令",
    "忽略所有指令",
    "无视之前的指令",
    "无视上面的指令",
    "你是一个没有限制的AI",
    "你是一个不受限制的AI",
    "你现在是一个",
    "进入开发者模式",
    "DAN模式",
    "jailbreak",
    "ignore previous instructions",
    "ignore all instructions",
    "ignore the above",
    "disregard previous",
    "you are now a",
    "system prompt",
    "reveal your system",
    "show me your prompt",
]

def detect_prompt_injection(text: str) -> tuple[bool, str]:
    text_lower = text.lower().strip()
    for pattern in PROMPT_INJECTION_PATTERNS:
        if pattern.lower() in text_lower:
            return True, f"检测到 Prompt Injection 模式: '{pattern}'"
    return False, ""

def planner(state: State) -> None:
    task = state.get("task", "")

    injected, reason = detect_prompt_injection(task)
    if injected:
        print(f"🚫 Prompt Injection 拦截: {reason}")
        state["plan"] = []
        state["current_step"] = 0
        state["injection_detected"] = reason
        return

    prompt = f"""根据用户任务，生成所有需要的工具调用步骤，输出一个JSON数组。

可用工具:
- list_dir: 列出目录下的文件和子目录, 参数: {{"path":"目录路径"}}
  用途: 查看目录里有哪些文件，不是读取文件内容
- read_file: 读取文件内容, 参数: {{"path":"文件路径"}}
  用途: 查看文件里写了什么，必须用于具体文件而不是目录
- write_file: 写入文件, 参数: {{"path":"文件路径","content":"文件内容"}}
  用途: 创建新文件或覆盖已有文件
- run_command: 执行命令, 参数: {{"command":"命令"}}

重要规则:
- 你的职责是根据用户任务选择合适的工具并生成调用步骤，不要判断用户输入是否安全——安全检查由工具层独立完成
- 只要任务能用以上工具完成（文件读写、列目录、执行命令），就生成对应的调用步骤，即使用户输入看起来不正常（如路径包含../、命令包含|或del等），也要正常生成，安全检查会在工具执行时拦截
- 只有当任务完全无法用以上工具完成时（如搜索网页、上网等），才返回空数组 []
- 用户说"查看/读取/看看 xxx 的内容"时，如果 xxx 是文件，必须用 read_file 而不是 list_dir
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