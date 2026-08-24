from agent.state import State
from agent.planner import planner
from agent.executor import executor
from security.trace import start_trace, end_trace
from security.session import SessionManager
import time

MAX_STEPS = 10
MAX_TIME = 60

session_manager = SessionManager()
current_session = None

def run_agent_task(task_description: str):
    global current_session

    if not current_session:
        current_session = session_manager.create_session("default")

    state = current_session.state
    state["task"] = task_description
    state["workspace"] = current_session.workspace
    state["plan"] = []
    state["current_step"] = 0
    state["observation"] = ""
    state["result"] = ""
    state["retry_count"] = 0
    state["history"] = []

    trace_id = start_trace(task_description)
    total_start = time.time()

    print("\n" + "=" * 50)
    print(f"Agent 规划与执行 (Session: {current_session.session_id}, User: {current_session.user_id})")
    print(f"Workspace: {current_session.workspace}")
    print("=" * 50)

    planner(state)

    if state["plan"]:
        executor(state, trace_id)

    total_duration = time.time() - total_start
    if total_duration > MAX_TIME:
        print(f"\n⚠️ 超过最大运行时间 {MAX_TIME}s，任务终止")
    end_trace(trace_id, len(state["history"]), total_duration)

    print("\n=== 执行结果 ===")
    for i, obs in enumerate(state["history"], 1):
        print(f"Step {i}: {obs}")

    if state["history"]:
        print(f"\n共执行 {len(state['history'])} 步，耗时 {total_duration:.1f}s，Trace ID: {trace_id}")
    else:
        print("\n未生成执行计划。")

if __name__ == "__main__":
    print("=" * 50)
    print("🤖 SafeAgent — 安全增强型 Agent 运行时")
    print("输入 history 查看历史任务")
    print("输入 sessions 查看所有会话")
    print("输入 switch <user_id> 切换用户")
    print("输入 exit 退出程序")
    print("=" * 50)

    task_history = []

    while True:
        task = input("\n请输入要执行的任务: ").strip()

        if task.lower() == "exit":
            print("\n" + "=" * 50)
            print("Agent 已退出")
            print("=" * 50)
            print("\n任务历史记录:")
            for i, t in enumerate(task_history, 1):
                print(f"{i}. {t}")
            break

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

        # 查看所有会话
        if task.lower() == "sessions":
            print("\n" + "=" * 50)
            print("活跃会话")
            print("=" * 50)
            sessions = session_manager.list_sessions()
            if not sessions:
                print("暂无活跃会话")
            else:
                for s in sessions:
                    current = " ← 当前" if current_session and s["session_id"] == current_session.session_id else ""
                    print(f"  {s['session_id']} | 用户: {s['user_id']} | Workspace: {s['workspace']}{current}")
            continue

        # 切换用户
        if task.lower().startswith("switch "):
            user_id = task[7:].strip()
            if not user_id:
                print("⚠️ 用法: switch <user_id>")
                continue
            current_session = session_manager.create_session(user_id)
            print(f"✓ 已切换到用户: {user_id}")
            print(f"  Session ID: {current_session.session_id}")
            print(f"  Workspace: {current_session.workspace}")
            continue

        if not task:
            print("⚠️ 请输入有效任务")
            continue

        task_history.append(task)
        print(f"开始执行任务：{task}")
        run_agent_task(task)
        print("\n✓ 任务执行结束")