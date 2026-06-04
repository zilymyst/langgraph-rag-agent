# agent_main.py
from agent.state import State
from agent.planner import planner
from agent.executor import executor
import copy

MAX_STEPS = 5  # 最多循环次数

def run_agent_task(task_description: str):
    # 初始化状态
    state: State = {
        "task": task_description,
        "plan": [],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []  # 新增历史记录
    }

    steps = 0
    while steps < MAX_STEPS:
        steps += 1
        print(f"\n=== Agent 循环 Step {steps} ===")

        # 生成计划
        planner(state)

        # 在计划里，把 Observation 填充给下一步（简单示例）
        # 如果 plan 中 write_file 没 content，就用上一轮 observation
        for step in state["plan"]:
            if step["tool"] == "write_file" and "content" not in step["args"]:
                step["args"]["content"] = state["observation"]

        # 执行计划
        executor(state)

        

        # 输出本轮结果
        print("=== 本轮观察结果 ===")
        for i, obs in enumerate(state["history"], 1):
           print(f"Step {i}: {obs}")
        # 判断任务是否完成
        if "任务执行完成" in state["result"] or not state["plan"]:
            print("\n任务完成或没有更多计划，退出循环。")
            break
        else:
            print("\n任务未完成，继续下一轮循环...\n")
            state["retry_count"] += 1

if __name__ == "__main__":
    print("任务四 Agent 测试入口（ReAct 循环增强版）")
    task = input("请输入要执行的任务: ")
    run_agent_task(task)