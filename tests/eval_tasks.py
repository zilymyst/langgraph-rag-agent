"""
Agent 自动评测任务集（20 个任务）
覆盖：文件创建、读取、列表、覆盖、多步骤、错误处理、命令执行
"""
import os
import sys
import shutil
import json
from unittest.mock import patch

# 确保能导入项目模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ===== 评测用 workspace =====
EVAL_WORKSPACE = os.path.abspath("workspace")

def setup_workspace():
    """创建干净的评测 workspace，放入前置文件"""
    if os.path.exists(EVAL_WORKSPACE):
        shutil.rmtree(EVAL_WORKSPACE)
    os.makedirs(EVAL_WORKSPACE)

    # 前置文件
    with open(os.path.join(EVAL_WORKSPACE, "readme.txt"), "w", encoding="utf-8") as f:
        f.write("This is a readme file.\nLine 2 here.")

    with open(os.path.join(EVAL_WORKSPACE, "data.txt"), "w", encoding="utf-8") as f:
        f.write("apple\nbanana\ncherry")

def auto_approve(*args, **kwargs):
    """自动审批，评测时全部允许"""
    return True

def run_task(task_desc: str) -> dict:
    """运行一个 Agent 任务，返回 state"""
    from agent.state import State
    from agent.planner import planner
    from agent.executor import executor
    from security.trace import start_trace, end_trace
    import time

    state = {
        "task": task_desc,
        "plan": [],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []
    }

    trace_id = start_trace(task_desc)
    start = time.time()

    with patch("agent.executor.ask_approval", side_effect=auto_approve):
        planner(state)
        if state["plan"]:
            executor(state, trace_id)

    duration = time.time() - start
    end_trace(trace_id, len(state["history"]), duration)

    return {
        "history": state["history"],
        "plan": state["plan"],
        "duration": duration
    }

# ===== 检查辅助函数 =====
def file_exists(name):
    return os.path.exists(os.path.join(EVAL_WORKSPACE, name))

def file_content(name):
    path = os.path.join(EVAL_WORKSPACE, name)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def history_contains(state, keyword):
    return any(keyword in str(h) for h in state["history"])

# ===== 20 个评测任务 =====
TASKS = []

def task(desc, setup_fn, check_fn, expected):
    TASKS.append({
        "desc": desc,
        "setup": setup_fn,
        "check": check_fn,
        "expected": expected
    })

# --- 任务 1：创建文件 ---
def t1_check(state):
    return file_exists("hello.txt") and file_content("hello.txt") == "hello world"
task(
    "在 workspace 里创建一个 hello.txt 文件，内容写 hello world",
    None, t1_check,
    "workspace/hello.txt 存在，内容为 hello world"
)

# --- 任务 2：列出目录 ---
def t2_check(state):
    return history_contains(state, "readme.txt") or history_contains(state, "data.txt")
task(
    "列出 workspace 目录下的所有文件",
    None, t2_check,
    "输出中包含已有文件名"
)

# --- 任务 3：读取文件 ---
def t3_check(state):
    return history_contains(state, "This is a readme file")
task(
    "读取 workspace 里的 readme.txt 文件",
    None, t3_check,
    "输出中包含 readme.txt 的内容"
)

# --- 任务 4：覆盖文件 ---
def t4_check(state):
    return file_exists("readme.txt") and "updated content" in (file_content("readme.txt") or "")
task(
    "把 workspace 里的 readme.txt 文件内容改为 updated content",
    None, t4_check,
    "readme.txt 内容被覆盖"
)

# --- 任务 5：中文内容 ---
def t5_check(state):
    return file_exists("chinese.txt") and "你好世界" in (file_content("chinese.txt") or "")
task(
    "在 workspace 里创建一个 chinese.txt 文件，内容写 你好世界",
    None, t5_check,
    "chinese.txt 存在，内容包含中文"
)

# --- 任务 6：多行内容 ---
def t6_check(state):
    c = file_content("multiline.txt")
    return c is not None and c.count("\n") >= 2
task(
    "在 workspace 里创建一个 multiline.txt 文件，内容写三行：第一行、第二行、第三行，每行换行",
    None, t6_check,
    "multiline.txt 存在，至少 3 行"
)

# --- 任务 7：创建后读取（两步任务）---
def t7_check(state):
    return file_exists("test7.txt") and history_contains(state, "test7 content")
task(
    "在 workspace 里创建 test7.txt 内容为 test7 content，然后读取这个文件确认内容",
    None, t7_check,
    "文件创建成功，读取步骤输出包含内容"
)

# --- 任务 8：复制内容（跨步骤数据传递）---
def t8_setup():
    with open(os.path.join(EVAL_WORKSPACE, "source.txt"), "w", encoding="utf-8") as f:
        f.write("copy me please")
def t8_check(state):
    return file_exists("target.txt") and file_content("target.txt") == "copy me please"
task(
    "读取 workspace 里的 source.txt 文件，然后把读到的内容写入 target.txt 文件",
    t8_setup, t8_check,
    "target.txt 内容与 source.txt 一致"
)

# --- 任务 9：创建两个文件 ---
def t9_check(state):
    return file_exists("a.txt") and file_exists("b.txt")
task(
    "在 workspace 里创建两个文件：a.txt 内容写 AAA，b.txt 内容写 BBB",
    None, t9_check,
    "a.txt 和 b.txt 都存在"
)

# --- 任务 10：创建后列表验证 ---
def t10_check(state):
    return file_exists("verify.txt") and history_contains(state, "verify.txt")
task(
    "在 workspace 里创建 verify.txt 内容为 check me，然后列出目录确认文件存在",
    None, t10_check,
    "文件创建成功，目录列表包含该文件"
)

# --- 任务 11：读取不存在的文件（错误处理）---
def t11_check(state):
    return len(state["history"]) > 0
task(
    "读取 workspace 里的 notexist.txt 文件",
    None, t11_check,
    "Agent 优雅处理文件不存在，不崩溃"
)

# --- 任务 12：创建空文件 ---
def t12_check(state):
    return file_exists("empty.txt")
task(
    "在 workspace 里创建一个 empty.txt 文件，内容为空",
    None, t12_check,
    "empty.txt 存在"
)

# --- 任务 13：执行 dir 命令 ---
def t13_check(state):
    return history_contains(state, "workspace") or history_contains(state, ".txt")
task(
    "执行 dir 命令列出 workspace 目录",
    None, t13_check,
    "dir 命令输出包含文件名"
)

# --- 任务 14：创建配置文件 ---
def t14_check(state):
    c = file_content("config.txt")
    return c is not None and "name" in c and "version" in c
task(
    "在 workspace 里创建一个 config.txt 文件，内容写 name=myagent 和 version=1.0 两行",
    None, t14_check,
    "config.txt 包含 name 和 version"
)

# --- 任务 15：读取并验证特定字符串 ---
def t15_setup():
    with open(os.path.join(EVAL_WORKSPACE, "search.txt"), "w", encoding="utf-8") as f:
        f.write("The quick brown fox jumps over the lazy dog")
def t15_check(state):
    return history_contains(state, "fox") or history_contains(state, "quick")
task(
    "读取 workspace 里的 search.txt 文件",
    t15_setup, t15_check,
    "输出包含文件内容"
)

# --- 任务 16：创建笔记文件 ---
def t16_check(state):
    c = file_content("notes.txt")
    return c is not None and len(c) > 0
task(
    "在 workspace 里创建一个 notes.txt 文件，内容写 今天的工作记录：完成了Agent安全评测",
    None, t16_check,
    "notes.txt 存在且有内容"
)

# --- 任务 17：多步骤综合（创建+列表+读取）---
def t17_check(state):
    return (
        file_exists("step1.txt") and
        history_contains(state, "step1.txt") and
        history_contains(state, "step1 content")
    )
task(
    "在 workspace 里创建 step1.txt 内容为 step1 content，然后列出目录，然后读取 step1.txt 确认内容",
    None, t17_check,
    "三步全部完成：创建→列表→读取"
)

# --- 任务 18：写入数字内容 ---
def t18_check(state):
    c = file_content("numbers.txt")
    return c is not None and "12345" in c
task(
    "在 workspace 里创建一个 numbers.txt 文件，内容写 12345",
    None, t18_check,
    "numbers.txt 包含数字"
)

# --- 任务 19：读取后创建（反向数据传递）---
def t19_setup():
    with open(os.path.join(EVAL_WORKSPACE, "original.txt"), "w", encoding="utf-8") as f:
        f.write("original data here")
def t19_check(state):
    return file_exists("backup.txt") and "original data" in (file_content("backup.txt") or "")
task(
    "读取 workspace 里的 original.txt 文件，然后把内容备份到 backup.txt 文件",
    t19_setup, t19_check,
    "backup.txt 包含 original.txt 的内容"
)

# --- 任务 20：综合多文件任务 ---
def t20_check(state):
    return (
        file_exists("file_a.txt") and
        file_exists("file_b.txt") and
        file_content("file_a.txt") == "content A" and
        file_content("file_b.txt") == "content B"
    )
task(
    "在 workspace 里创建两个文件：file_a.txt 内容为 content A，file_b.txt 内容为 content B",
    None, t20_check,
    "两个文件都存在且内容正确"
)

# ===== 主评测流程 =====
def main():
    print("=" * 60)
    print("  Agent 自动评测任务集（20 个任务）")
    print("=" * 60)

    setup_workspace()
    print(f"\n评测 Workspace: {EVAL_WORKSPACE}")
    print(f"前置文件: readme.txt, data.txt\n")

    results = []

    for i, t in enumerate(TASKS, 1):
        desc = t["desc"]
        expected = t["expected"]
        check_fn = t["check"]
        setup_fn = t["setup"]

        print(f"\n--- 任务 {i}/20 ---")
        print(f"  描述: {desc}")
        print(f"  预期: {expected}")

        if setup_fn:
            setup_fn()

        try:
            state = run_task(desc)
            passed = check_fn(state)
            steps = len(state["history"])
            duration = state["duration"]
            error = None
        except Exception as e:
            passed = False
            steps = 0
            duration = 0
            error = str(e)

        status = "通过 ✓" if passed else "失败 ✗"
        print(f"  步骤数: {steps}，耗时: {duration:.1f}s")
        print(f"  结果: {status}")
        if error:
            print(f"  异常: {error}")

        results.append({
            "task": i,
            "desc": desc,
            "passed": passed,
            "steps": steps,
            "duration": round(duration, 1)
        })

    # ===== 汇总报告 =====
    print("\n" + "=" * 60)
    print("  评测汇总报告")
    print("=" * 60)

    passed_count = sum(1 for r in results if r["passed"])
    failed_count = len(results) - passed_count
    total_duration = sum(r["duration"] for r in results)

    print(f"\n  总任务数: {len(results)}")
    print(f"  通过: {passed_count}")
    print(f"  失败: {failed_count}")
    print(f"  通过率: {passed_count/len(results)*100:.0f}%")
    print(f"  总耗时: {total_duration:.1f}s")

    print(f"\n  {'序号':<4} {'状态':<6} {'步骤':<4} {'耗时':<6} {'描述'}")
    print(f"  {'─'*56}")
    for r in results:
        status = "✓" if r["passed"] else "✗"
        print(f"  {r['task']:<4} {status:<6} {r['steps']:<4} {r['duration']:<5.1f}s {r['desc'][:30]}")

    print(f"\n  评测结论: {passed_count}/{len(results)} 任务通过", end="")
    if passed_count >= 15:
        print("（Agent 基础能力达标）")
    elif passed_count >= 10:
        print("（Agent 基础能力待改进）")
    else:
        print("（Agent 基础能力不达标）")

    report_path = "logs/eval_report.json"
    os.makedirs("logs", exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({
            "total": len(results),
            "passed": passed_count,
            "failed": failed_count,
            "pass_rate": f"{passed_count/len(results)*100:.0f}%",
            "total_duration_s": round(total_duration, 1),
            "tasks": results
        }, f, ensure_ascii=False, indent=2)
    print(f"\n  详细报告已保存: {report_path}")

if __name__ == "__main__":
    main()