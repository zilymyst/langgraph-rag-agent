def classify_intent(text: str) -> str:
    """Classify the user's intent.

    Returns one of: 'exit', 'history', 'list_skills', 'task', 'memory', 'chat'.
    Special commands are checked first so they are not misclassified by the router.
    """
    if not isinstance(text, str):
        return "chat"

    text = text.strip()
    lower = text.lower()

    # Special commands: handle before other intent classification
    if lower in ("exit", "history", "list_skills", "memory"):
        return lower

    # Task-related keywords
    task_keywords = [
        "帮我",
        "统计",
        "读取",
        "查看",
        "复制",
        "创建",
        "执行",
        "运行",
    ]
    for keyword in task_keywords:
        if keyword in text:
            return "task"

    # Memory-related keywords
    memory_keywords = [
        "喜欢",
        "学校",
        "专业",
        "目标",
        "计划",
        "准备",
        "学习",
        "擅长",
        "学生",
        "大一",
        "大二",
        "大三",
    ]
    for keyword in memory_keywords:
        if keyword in text:
            return "memory"

    # Default to chat
    return "chat"