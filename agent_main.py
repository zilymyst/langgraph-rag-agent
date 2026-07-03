# agent_main.py
from agent import state
from agent.state import State
from agent.planner import planner
from agent.executor import executor
from agent.router import classify_intent
import copy
from skills.skill_manager import SkillManager
from memory.memory_manager import MemoryManager
from litellm import completion

# 初始化技能管理器和记忆管理器
skill_manager = SkillManager()
memory_manager = MemoryManager()

# 设定任务执行时的最大循环步数
MAX_STEPS = 5  # 最多循环次数


def run_agent_task(task_description: str):
    """
    运行一个任务的执行流程，包含规划和执行循环
    :param task_description: 用户输入的任务描述
    """
    # 初始化状态（类型注解+清晰注释）
    state: State = {
        "task": task_description.strip(),
        "plan": [],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []  # 任务执行历史记录
    }
    # 重置状态，防止上轮残留（单独注释说明）
    state["plan"] = []
    state["history"] = []
    state["observation"] = ""
    state["result"] = ""

    steps = 0
    while steps < MAX_STEPS:
        steps += 1
        print(f"\n[Step {steps}] 开始执行")
        
        # 生成执行计划
        try:
            planner(state)
            print(f"DEBUG: 生成的执行计划 → {state['plan']}")
        except Exception as e:
            print(f"⚠️ 生成计划失败: {e}")
            state["result"] = "任务执行失败（计划生成异常）"
            break

        # 若计划为空，终止循环
        if not state["plan"]:
            print("📌 无执行计划，终止任务")
            break

        # 遍历计划中的每一步进行处理（修复核心缩进错误）
        for step in state["plan"]:
            # 防御式编程：确保step是字典类型
            if not isinstance(step, dict):
                print(f"⚠️ 无效的步骤格式: {step}，跳过该步骤")
                continue

            # 补全write_file的content参数（用上一轮observation）
            tool = step.get("tool")
            args = step.get("args", {})
            if tool == "write_file" and "content" not in args:
                step["args"]["content"] = state["observation"]
                print(f"📝 自动补全write_file内容: {state['observation'][:50]}...")

            # 执行当前步骤（增加异常捕获）
            try:
                executor(state)
            except Exception as e:
                print(f"⚠️ 执行步骤[{tool}]失败: {e}")
                state["history"].append({"tool": tool, "result": f"执行失败: {e}"})
                continue

        # 打印本轮执行结果（优化历史记录展示逻辑）
        print(f"\n[Step {steps}] 执行结果:")
        for idx, obs in enumerate(state["history"][-len(state["plan"]):], 1):  # 只打印本轮步骤的结果
            if isinstance(obs, dict):
                tool_name = obs.get("tool", "未知工具")
                tool_result = obs.get("result", "无结果")
                print(f"  子步骤{idx} - {tool_name}: {tool_result[:200]}..." if len(tool_result) > 200 else f"  子步骤{idx} - {tool_name}: {tool_result}")
            else:
                print(f"  子步骤{idx}: {obs[:200]}..." if len(str(obs)) > 200 else f"  子步骤{idx}: {obs}")

        # 判断任务是否完成
        if "任务执行完成" in state["result"]:
            print("\n✅ 任务完成，退出循环")
            break
        else:
            print("\n🔄 任务未完成，继续下一轮循环...")
            state["retry_count"] += 1

    # 循环结束后提示超出最大步数
    if steps >= MAX_STEPS and "任务执行完成" not in state["result"]:
        print(f"\n⚠️ 已达到最大循环步数({MAX_STEPS})，强制终止任务")
        state["result"] = f"任务未完成（超出最大执行步数{MAX_STEPS}）"


def main():
    """主函数：处理用户输入，分发不同指令"""
    print("🤖 Task6 Agent 启动")
    print("输入说明：")
    print("  exit      - 退出程序（并查看任务历史）")
    print("  history   - 查看历史任务")
    print("  memory    - 查看记忆 | remember <内容> - 保存记忆 | search <关键词> - 搜索记忆")
    print("  list_skills - 查看可用技能")
    print("  skill_info <技能名> - 查看技能详情")
    print("  use_skill <技能名> <参数> - 执行指定技能")
    print("  auto_skill <任务> - 自动选择技能执行")
    print("-" * 50)

    task_history = []  # 任务历史记录

    while True:
        task = input("\n请输入要执行的任务: ").strip()
        if not task:  # 处理空输入
            print("⚠️ 请输入有效任务")
            continue

        # 1. 退出程序
        if task.lower() == "exit":
            print("\n" + "=" * 50)
            print("Agent 已退出")
            print("=" * 50)
            print("\n📜 任务历史记录:")
            for i, t in enumerate(task_history, 1):
                print(f"{i}. {t}")
            break

        # 2. 查看历史任务
        if task.lower() == "history":
            print("\n" + "=" * 50)
            print("📜 历史任务记录")
            print("=" * 50)
            if not task_history:
                print("暂无历史任务")
            else:
                for i, t in enumerate(task_history, 1):
                    print(f"{i}. {t}")
            continue

        # 3. 查看可用技能
        if task.lower() == "list_skills":
            print("\n🔧 可用技能：")
            skills = skill_manager.list_skills()
            if not skills:
                print("暂无可用技能")
            else:
                for i, skill in enumerate(skills, 1):
                    print(f"{i}. {skill}")
            continue

        # 4. 记忆相关操作（合并冗余逻辑）
        if task.lower().startswith(("memory", "remember ", "search ")):
            # 查看记忆
            if task.lower() == "memory":
                memories = memory_manager.list_memories()
                print("\n🧠 当前记忆:")
                if not memories:
                    print("暂无记忆")
                else:
                    for i, m in enumerate(memories, 1):
                        print(f"{i}. {m['content']}")
            # 保存记忆
            elif task.lower().startswith("remember "):
                content = task[len("remember "):].strip()
                if content:
                    memory_manager.save_memory(content)
                    print(f"🧠 已保存记忆: {content}")
                    task_history.append(task)
                else:
                    print("⚠️ 记忆内容不能为空")
            # 搜索记忆
            elif task.lower().startswith("search "):
                keyword = task[len("search "):].strip()
                if keyword:
                    results = memory_manager.search_memory(keyword)
                    print(f"\n🔍 搜索结果（关键词：{keyword}）:")
                    if not results:
                        print("未找到匹配内容")
                    else:
                        for i, r in enumerate(results, 1):
                            print(f"{i}. {r['content']}")
                else:
                    print("⚠️ 搜索关键词不能为空")
            continue

        # 5. 意图分类（仅处理非记忆/基础指令的任务）
        intent = classify_intent(task)
        print(f"\n[Intent] 识别意图: {intent}")

        # 6. 聊天模式
        if intent == "chat":
            # 语义检索相关记忆
            memories = memory_manager.search_memory(task)
            # 调试MEM0检索（保留但优化异常处理）
            if memory_manager.mem0:
                try:
                    mem0_result = memory_manager.mem0.search(task, filters={"user_id": "default_user"})
                    print(f"DEBUG: MEM0 原始检索结果 → {mem0_result}")
                except Exception as e:
                    print(f"⚠️ MEM0 检索失败: {e}")
            # 构造记忆文本
            memory_text = "\n".join([f"- {m['content']}" for m in memories]) if memories else "（暂无相关历史记忆）"
            # 构造prompt
            prompt = f"""
你是一个智能助手，请结合用户的长期记忆回答问题。

用户长期记忆：
{memory_text}

用户当前问题：
{task}
"""
            # 调用LLM（增加异常捕获）
            try:
                response = completion(
                    model="deepseek/deepseek-chat",
                    messages=[{"role": "user", "content": prompt}],
                    timeout=30
                )
                print("\n🤖 回答:", response.choices[0].message.content)
            except Exception as e:
                print(f"⚠️ 聊天回复生成失败: {e}")
            task_history.append(task)
            continue
                # 新增：记忆意图 - 自动保存
        
        if intent == "memory":
            memory_manager.save_memory(task)
            print(f"🧠 已自动识别并保存记忆: {task}")
            task_history.append(task)
            continue

        # 7. 技能相关操作
        if task.startswith(("use_skill", "skill_info", "auto_skill")):
            # 执行指定技能
            if task.startswith("use_skill"):
                parts = task.split()
                if len(parts) < 2:
                    print("⚠️ 用法: use_skill <skill_name> [args...]")
                else:
                    skill_name = parts[1]
                    args = parts[2:]
                    try:
                        result = skill_manager.execute(skill_name, *args)
                        print(f"\n🔧 技能执行结果: {result}")
                    except Exception as e:
                        print(f"⚠️ 技能[{skill_name}]执行失败: {e}")
            # 查看技能详情
            elif task.startswith("skill_info"):
                parts = task.split()
                if len(parts) < 2:
                    print("⚠️ 用法: skill_info <skill_name>")
                else:
                    skill_name = parts[1]
                    try:
                        info = skill_manager.skill_info(skill_name)
                        print(f"\n🔧 技能[{skill_name}]详情: {info}")
                    except Exception as e:
                        print(f"⚠️ 获取技能[{skill_name}]详情失败: {e}")
            # 自动选择技能
            elif task.startswith("auto_skill"):
                task_text = task[len("auto_skill "):].strip()
                if not task_text:
                    print("⚠️ 用法: auto_skill <任务描述>")
                else:
                    try:
                        result = skill_manager.auto_select_and_execute(task_text)
                        print(f"\n🔧 自动技能执行结果: {result}")
                    except Exception as e:
                        print(f"⚠️ 自动选择技能执行失败: {e}")
            task_history.append(task)
            continue

        # 8. 普通任务：交给Agent执行
        task_history.append(task)
        print(f"\n🚀 开始执行任务：{task}")
        run_agent_task(task)
        print("\n✓ 任务执行结束")


if __name__ == "__main__":
    main()