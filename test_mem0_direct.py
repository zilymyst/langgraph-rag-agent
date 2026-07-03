#!/usr/bin/env python3
"""直接测试 mem0 的 add 和 search 功能"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memory.memory_manager import MemoryManager

print("=" * 60)
print("测试 mem0 直接调用")
print("=" * 60)

# 初始化 MemoryManager
print("\n1️⃣ 初始化 MemoryManager...")
memory_manager = MemoryManager()
print(f"   ✓ mem0 对象: {memory_manager.mem0}")
print(f"   ✓ 对象类型: {type(memory_manager.mem0)}")

# 测试 add
print("\n2️⃣ 直接调用 mem0.add()...")
try:
    result = memory_manager.mem0.add(
        "test memory 这是一个测试消息",
        user_id="default_user"
    )
    print(f"   ✓ 添加成功！")
    print(f"   ✓ 返回值: {result}")
    print(f"   ✓ 返回类型: {type(result)}")
except Exception as e:
    print(f"   ✗ 添加失败: {e}")
    sys.exit(1)

# 测试 search
print("\n3️⃣ 直接调用 mem0.search()...")
try:
    search_result = memory_manager.mem0.search("test")
    print(f"   ✓ 搜索成功！")
    print(f"   ✓ 搜索结果: {search_result}")
    print(f"   ✓ 结果类型: {type(search_result)}")
except Exception as e:
    print(f"   ✗ 搜索失败: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 所有测试完成")
print("=" * 60)
