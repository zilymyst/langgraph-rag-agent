"""
死循环检测测试
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.state import State
from agent.executor import executor

def test_loop_detection():
    """测试：LLM 返回重复步骤时，executor 应检测并终止"""
    print("=" * 50)
    print("测试：死循环检测")
    print("=" * 50)

    # 模拟 LLM 返回5个相同的 read_file
    state: State = {
        "task": "测试死循环",
        "plan": [
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
        ],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []
    }

    executor(state)

    print(f"\n执行了 {len(state['history'])} 步")
    for i, h in enumerate(state["history"], 1):
        print(f"  Step {i}: {h[:80]}")

    # 验证：应该在第3步之后检测到死循环并终止
    last_entry = state["history"][-1]
    if "死循环" in last_entry:
        print(f"\n✓ 死循环检测成功：在第 {len(state['history'])} 步终止")
        return True
    else:
        print(f"\n✗ 死循环检测失败：执行了全部 {len(state['history'])} 步")
        return False

def test_no_false_positive():
    """测试：不同参数的工具调用不应被误判为死循环"""
    print("\n" + "=" * 50)
    print("测试：不同参数不误判")
    print("=" * 50)

    state: State = {
        "task": "测试非死循环",
        "plan": [
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/copy_test.txt"}},
            {"tool": "read_file", "args": {"path": "workspace/hello.txt"}},
        ],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []
    }

    executor(state)

    print(f"\n执行了 {len(state['history'])} 步")
    for i, h in enumerate(state["history"], 1):
        print(f"  Step {i}: {h[:80]}")

    last_entry = state["history"][-1]
    if "死循环" not in last_entry and len(state["history"]) == 3:
        print(f"\n✓ 未误判：3步全部正常执行")
        return True
    else:
        print(f"\n✗ 误判为死循环")
        return False

def test_mixed_loop():
    """测试：中间有不同步骤但整体重复"""
    print("\n" + "=" * 50)
    print("测试：不同工具不触发死循环")
    print("=" * 50)

    state: State = {
        "task": "测试混合",
        "plan": [
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "list_dir", "args": {"path": "workspace"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
            {"tool": "list_dir", "args": {"path": "workspace"}},
            {"tool": "read_file", "args": {"path": "workspace/test.txt"}},
        ],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []
    }

    executor(state)

    print(f"\n执行了 {len(state['history'])} 步")
    for i, h in enumerate(state["history"], 1):
        print(f"  Step {i}: {h[:80]}")

    # 虽然有重复，但不连续重复，不应触发死循环
    last_entry = state["history"][-1]
    if "死循环" not in last_entry:
        print(f"\n✓ 未误判：交替调用不算死循环")
        return True
    else:
        print(f"\n✗ 误判为死循环")
        return False

if __name__ == "__main__":
    print("死循环检测测试\n")

    results = []
    results.append(("死循环检测", test_loop_detection()))
    results.append(("不误判测试", test_no_false_positive()))
    results.append(("交替调用测试", test_mixed_loop()))

    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"  {name}: {status}")

    all_passed = all(r[1] for r in results)
    print(f"\n总体: {'全部通过' if all_passed else '存在失败'}")