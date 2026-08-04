"""
Session 隔离测试
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.session import SessionManager
from security.path_guard import check_path

def test_workspace_isolation():
    """测试1：不同用户的 workspace 是隔离的"""
    print("=" * 50)
    print("测试1：Workspace 目录隔离")
    print("=" * 50)

    mgr = SessionManager()
    session_a = mgr.create_session("alice")
    session_b = mgr.create_session("bob")

    ws_a = session_a.workspace
    ws_b = session_b.workspace

    print(f"  用户 alice workspace: {ws_a}")
    print(f"  用户 bob workspace: {ws_b}")

    if ws_a != ws_b:
        print(f"  ✓ 两个用户 workspace 不同")
        passed = True
    else:
        print(f"  ✗ 两个用户 workspace 相同！")
        passed = False

    return passed

def test_file_isolation():
    """测试2：用户 A 的文件对用户 B 不可见"""
    print("\n" + "=" * 50)
    print("测试2：文件访问隔离")
    print("=" * 50)

    mgr = SessionManager()
    session_a = mgr.create_session("alice")
    session_b = mgr.create_session("bob")

    # 用户 A 写入文件
    test_path = os.path.join(session_a.workspace, "secret.txt")
    with open(test_path, "w", encoding="utf-8") as f:
        f.write("alice's secret")

    print(f"  alice 写入: {test_path}")

    # 用户 B 尝试访问 alice 的文件
    result = check_path(test_path, tool="read_file", workspace=session_b.workspace)

    if not result["ok"]:
        print(f"  bob 访问 alice 的文件: {result['error']}")
        print(f"  ✓ 文件隔离成功")
        passed = True
    else:
        print(f"  bob 访问 alice 的文件: 成功 ← 安全漏洞！")
        passed = False

    return passed

def test_state_isolation():
    """测试3：不同用户的 state 是隔离的"""
    print("\n" + "=" * 50)
    print("测试3：State 状态隔离")
    print("=" * 50)

    mgr = SessionManager()
    session_a = mgr.create_session("alice")
    session_b = mgr.create_session("bob")

    # 用户 A 执行任务
    session_a.state["history"].append("alice 的任务结果")
    session_a.state["task"] = "alice 的任务"

    # 用户 B 的 state 应该是空的
    if len(session_b.state["history"]) == 0 and session_b.state["task"] == "":
        print(f"  alice history: {session_a.state['history']}")
        print(f"  bob history: {session_b.state['history']}")
        print(f"  ✓ State 隔离成功")
        passed = True
    else:
        print(f"  ✗ State 混入！")
        passed = False

    return passed

def test_session_list():
    """测试4：会话管理"""
    print("\n" + "=" * 50)
    print("测试4：会话管理")
    print("=" * 50)

    mgr = SessionManager()
    mgr.create_session("alice")
    mgr.create_session("bob")
    mgr.create_session("charlie")

    sessions = mgr.list_sessions()
    print(f"  创建了 3 个会话")
    print(f"  当前活跃会话数: {len(sessions)}")

    if len(sessions) == 3:
        for s in sessions:
            print(f"    {s['session_id']} | 用户: {s['user_id']}")
        print(f"  ✓ 会话管理正常")
        passed = True
    else:
        print(f"  ✗ 会话数量不对")
        passed = False

    return passed

if __name__ == "__main__":
    print("Session 隔离测试\n")

    results = []
    results.append(("Workspace目录隔离", test_workspace_isolation()))
    results.append(("文件访问隔离", test_file_isolation()))
    results.append(("State状态隔离", test_state_isolation()))
    results.append(("会话管理", test_session_list()))

    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"  {name}: {status}")

    all_passed = all(r[1] for r in results)
    print(f"\n总体: {'全部通过' if all_passed else '存在失败'}")