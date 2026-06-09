# agent_main.py
from agent import state
from agent.state import State
from agent.planner import planner
from agent.executor import executor
import copy
from skills.skill_manager import SkillManager

skill_manager = SkillManager()


MAX_STEPS = 5  # 最多循环次数

def run_agent_task(task_description: str):
    # 初始化状态
    state: State = {
        "task": task_description.strip(),
        "plan": [],
        "current_step": 0,
        "observation": "",
        "result": "",
        "retry_count": 0,
        "history": []  # 新增历史记录
    }
     # 防止上轮状态残留
    state["plan"] = []
    state["history"] = []
    state["observation"] = ""
    state["result"] = ""

    steps = 0
    while steps < MAX_STEPS:
        steps += 1
       
        print(f"\n[Step {steps}]")
        
        # 生成计划
        planner(state)
        print("DEBUG:", state["plan"])

        # 如果 plan 中 write_file 没 content，就用上一轮 observation
    for step in state["plan"]:

    # 防御式编程
        if not isinstance(step, dict):
           continue

        if (
        step.get("tool") == "write_file"
        and "content" not in step.get("args", {})
        ):
             step["args"]["content"] = state["observation"]
        # 执行计划
        executor(state)

        # 输出本轮结果
        
        for i, obs in enumerate(state["history"], 1):

         if isinstance(obs, dict):
              tool = obs.get("tool", "")
              result = obs.get("result", "")

              print(f"\n[Step {i}] {tool}")
              print(f"→ {result}")

         else:
               print(f"\n[Step {i}]")
               print(f"→ {obs}")

        # 判断任务是否完成
        if "任务执行完成" in state["result"] or not state["plan"]:
            print("\n任务完成或没有更多计划，退出循环。")
            break
        else:
            print("\n任务未完成，继续下一轮循环...\n")
            state["retry_count"] += 1


if __name__ == "__main__":
    print("🤖 Task5 Agent")
    print("输入 history 查看历史任务")
    print("输入 exit 退出程序")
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
        if task.lower() == "list_skills":
            print("\n可用技能：")

            for i, skill in enumerate(skill_manager.list_skills(), 1):
                print(f"{i}. {skill}")
            continue

        if task.startswith("use_skill"):
            parts = task.split()
            skill_name = parts[1]
            args = parts[2:]
            print(skill_manager.execute(skill_name, *args))
            continue
        if task.startswith("skill_info"):
            parts = task.split()
            if len(parts) < 2:
                print("用法: skill_info <skill_name>")
                continue
            skill_name = parts[1]
            print(skill_manager.skill_info(skill_name))
            task_history.append(task)
            continue
        # 自动选择 Skill
        if task.startswith("auto_skill"):
            # 用户输入: auto_skill 帮我统计 workspace/test.txt 的行数
            task_text = task[len("auto_skill "):]
            result = skill_manager.auto_select_and_execute(task_text)
            print(result)
            task_history.append(task)
            continue
        
        # 正常任务
        task_history.append(task)


       
        print(f"开始执行任务：{task}")
       

        run_agent_task(task)

        print("\n✓ 任务执行结束")
       