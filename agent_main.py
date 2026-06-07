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
        print("\n" + "=" * 50)
        print(f"Agent 循环 Step {steps}")
        print("=" * 50)

        # 生成计划
        planner(state)

        # 如果 plan 中 write_file 没 content，就用上一轮 observation
        for step in state["plan"]:
            if step["tool"] == "write_file" and "content" not in step["args"]:
                step["args"]["content"] = state["observation"]

        # 执行计划
        executor(state)

        # 输出本轮结果
        print("\n=== 本轮观察结果 ===")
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
    print("=" * 50)
    print("🤖 Task4 Agent（持续运行增强版）")
    print("输入 history 查看历史任务")
    print("输入 exit 退出程序")
    print("=" * 50)

    task_history = []

    while True:
        task = input("\n请输入要执行的任务: ").strip()

        # 退出
        if task.lower() == "exit":
            print("\n" + "=" * 50)
            print("Agent 已退出")
            print("=" * 50)
            print("\n任务历史记录:")
            for i, t in enumerate(task_history, 1):
                print(f"{i}. {t}")
            break

        # 查看历史
        if task.lower() == "history":
            print("\n" + "=" * 50)
            print("历史任务记录")
            print("=" * 50)
            if not task_history:
                print("暂无历史任务")
            else:
                for i, t in enumerate(task_history, 1):
                    print(f"{i}. {t}")
            continue

        # 正常任务
        task_history.append(task)

       
        print(f"开始执行任务：{task}")
       

        run_agent_task(task)

        print("\n✓ 任务执行结束")
       