# agent/state.py
from typing import TypedDict, List, Dict, Any

class State(TypedDict):
    task: str                   # 用户输入任务
    workspace: str              # 当前会话 workspace 路径
    plan: List[Dict[str, Any]]  # Planner生成的任务列表
    current_step: int           # Executor当前执行步骤
    observation: str            # 每步工具执行结果
    result: str                 # 最终结果
    history: List[str]          # 历史记录
    retry_count: int