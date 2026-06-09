import os
import importlib.util
import re



class SkillManager:
    def __init__(self, skills_dir="skills"):
        self.skills_dir = skills_dir
        self.skills = {}  # 保存所有 Skill 信息
        self.load_skills()

    def load_skills(self):
        """扫描 skills/ 文件夹，加载 Skill 描述和接口"""
        for skill_name in os.listdir(self.skills_dir):
            skill_path = os.path.join(self.skills_dir, skill_name)
            if not os.path.isdir(skill_path):
                continue
            # 跳过 SkillManager 自身
            if skill_name == "skill_manager.py" or skill_name == "__pycache__":
                continue

            # 读取 skill.md
            md_file = os.path.join(skill_path, "skill.md")
            description = ""
            if os.path.exists(md_file):
                with open(md_file, "r", encoding="utf-8") as f:
                    description = f.read()

            # 导入 skill.py
            py_file = os.path.join(skill_path, "skill.py")
            if os.path.exists(py_file):
                spec = importlib.util.spec_from_file_location(skill_name, py_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                func = getattr(module, "run", None)
                if func:
                    self.skills[skill_name] = {
                        "description": description,
                        "module": module,
                        "func": func
                    }

    def list_skills(self):
        return list(self.skills.keys())

    def execute(self, skill_name, *args):
        if skill_name not in self.skills:
            return f"Skill {skill_name} 不存在"
        return self.skills[skill_name]["func"](*args)

    def get_description(self, skill_name):
        if skill_name not in self.skills:
            return f"Skill {skill_name} 不存在"
        return self.skills[skill_name]["description"]
    
    def skill_info(self, skill_name):
         """获取 Skill 的详细信息"""
         if skill_name not in self.skills:
               return f"Skill {skill_name} 不存在"
         return self.skills[skill_name]["description"]


    def auto_select_and_execute(self, task_text):
        """
        根据用户输入的自然语言任务描述，自动选择最匹配的 Skill 并执行
        """
        for skill_name, skill_info in self.skills.items():
            description = skill_info["description"].lower()
            # 简单匹配：如果 task_text 包含 description 中的关键词，就调用
            for keyword in ["行数", "统计", "摘要", "总结", "文本"]:
                if keyword in task_text.lower() and keyword in description:
                    # 找到匹配 Skill
                    # 用正则提取 workspace 下的文件路径
                    match = re.search(r"workspace/\S+", task_text)
                    if not match:
                        return "未找到文件路径"
                    file_arg = match.group()
                    return skill_info["func"](file_arg)
        return "没有找到匹配的 Skill"