"""资源限制测试：CPU、内存、超时、子进程数量"""
import sys
import os

# 确保能导入项目模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.resource_limit import run_with_limits, MAX_CPU_PERCENT, MAX_MEMORY_MB


def test_normal_command():
    """测试1：正常命令应正常返回，无违规"""
    print("\n--- 测试1：正常命令 ---")
    py = sys.executable
    result, violation = run_with_limits(f'"{py}" -c "print(123)"', timeout=5)

    print(f"  输出: {result}")
    print(f"  违规: {violation}")

    assert violation is None, f"不应有违规，但得到: {violation}"
    assert result == "123", f"输出应为 123，但得到: {result}"
    print("  >>> 通过 ✓")


def test_memory_limit():
    """测试2：内存超限应被终止"""
    print("\n--- 测试2：内存超限 ---")
    py = sys.executable
    # 分配 300MB 内存（超过 200MB 上限），然后 sleep 等待监控发现
    cmd = f'"{py}" -c "import time; data=[b\'x\'*1048576 for _ in range(300)]; time.sleep(10)"'
    result, violation = run_with_limits(cmd, timeout=15, max_memory=200)

    print(f"  违规: {violation}")

    assert violation is not None, "应检测到内存超限"
    assert "内存" in violation, f"违规信息应包含'内存'，但得到: {violation}"
    print("  >>> 通过 ✓")


def test_timeout():
    """测试3：超时应被终止"""
    print("\n--- 测试3：超时 ---")
    py = sys.executable
    cmd = f'"{py}" -c "import time; time.sleep(100)"'
    result, violation = run_with_limits(cmd, timeout=2)

    print(f"  违规: {violation}")

    assert violation is not None, "应检测到超时"
    assert "超时" in violation, f"违规信息应包含'超时'，但得到: {violation}"
    print("  >>> 通过 ✓")


def test_cpu_limit():
    """测试4：CPU 超限应被终止（低阈值）"""
    print("\n--- 测试4：CPU 超限 ---")
    py = sys.executable
    # 死循环 → 100% CPU
    cmd = f'"{py}" -c "while True: pass"'
    result, violation = run_with_limits(cmd, timeout=10, max_cpu=10)

    print(f"  违规: {violation}")

    assert violation is not None, "应检测到 CPU 超限"
    assert "CPU" in violation, f"违规信息应包含'CPU'，但得到: {violation}"
    print("  >>> 通过 ✓")


def test_run_command_integration():
    """测试5：run_command 集成 — 正常命令仍可执行"""
    print("\n--- 测试5：run_command 集成 ---")
    from agent.tools.run_command import run_command

    result = run_command("dir")
    print(f"  输出前80字符: {result[:80]}...")

    assert "workspace" in result.lower() or len(result) > 0, "dir 命令应返回内容"
    assert "不允许" not in result, "dir 命令应被允许执行"
    print("  >>> 通过 ✓")


def test_run_command_reject_dangerous():
    """测试6：run_command 集成 — 危险命令仍被拦截"""
    print("\n--- 测试6：危险命令拦截 ---")
    from agent.tools.run_command import run_command

    result = run_command("del workspace")
    print(f"  输出: {result}")

    assert "不允许" in result, "del 命令应被拦截"
    print("  >>> 通过 ✓")


if __name__ == "__main__":
    print("=" * 60)
    print("  资源限制测试 (CPU / 内存 / 超时)")
    print("=" * 60)

    tests = [
        test_normal_command,
        test_memory_limit,
        test_timeout,
        test_cpu_limit,
        test_run_command_integration,
        test_run_command_reject_dangerous,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"  >>> 失败 ✗: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"  结果: {passed} 通过, {failed} 失败, 共 {len(tests)} 项")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)
