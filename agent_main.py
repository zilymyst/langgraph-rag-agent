# agent_main.py
from agent.state import State
from agent.planner import planner
from agent.executor import executor
from security.trace import start_trace, end_trace
import time

MAX_STEPS = 5  # 最多循环次数

def run_agent_task(task_description: str):
    state: State = {
        "task": task_description,
        "plan": [],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []
    }

    # 开始 Trace
    trace_id = start_trace(task_description)
    total_start = time.time()


    print("\n" + "=" * 50)
    print("Agent 规划与执行")
    print("=" * 50)

    # 一次规划
    planner(state)

    # 一次执行
    if state["plan"]:
        executor(state,trace_id)

    # 结束 Trace
    total_duration = time.time() - total_start
    end_trace(trace_id, len(state["history"]), total_duration)


    # 输出结果
    print("\n=== 执行结果 ===")
    for i, obs in enumerate(state["history"], 1):
        print(f"Step {i}: {obs}")

    if state["history"]:
        print(f"\n共执行 {len(state['history'])} 步，耗时 {total_duration:.1f}s，Trace ID: {trace_id}")
    else:
        print("\n未生成执行计划。")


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
       