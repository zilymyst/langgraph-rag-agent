# 暑期考核开发日志

## 第 1 天：确定最终方向与开发分支

日期：2026-07-11

### 今日目标

从 `task4` 创建最终开发分支 `summer-exam-safe-agent`，确认项目当前能否运行，并记录当前状态。

### 最终方向

可靠 Agent Runtime + Sandbox 与 Agent 安全。

### 项目定位

本项目计划实现一个可运行、可追踪、可评测、带工具权限控制和安全审计日志的 Agent 系统。公共主线覆盖 Agent Runtime，选做方向聚焦 Sandbox 与 Agent 安全。

### 分支情况

- 基础分支：`task4`
- 最终开发分支：`summer-exam-safe-agent`
- 当前状态：已成功从 `task4` 创建并切换到 `summer-exam-safe-agent`

### 项目入口检查

当前目录：`D:\Code\agent-project`

发现的 Python 文件：

- `main.py`
- `agent_main.py`
- `test_browser.py`
- `test_mini.py`
- `test_playwright.py`

初步判断：

- `agent_main.py`：当前可运行的 Task4 Agent 入口
- `main.py`：待后续确认用途
- `test_browser.py`、`test_mini.py`、`test_playwright.py`：测试或工具验证脚本，暂不作为今日重点

### 今日运行命令

```bash uv run python agent_main.py

### 当前运行结果

- 是否成功：成功
- 程序输出：`Task4 Agent（持续运行增强版）`
- 支持命令：`history` 查看历史任务，`exit` 退出程序
- 当前状态：程序能够进入交互式任务输入状态

### 运行过程中的提示

运行时出现 LiteLLM 警告：

```text LiteLLM: Failed to fetch remote model cost map ... Falling back to local backup.


初步判断该警告不影响程序启动，因为系统已回退到本地备份。

### 当前已有能力初步判断

- 是否有工具调用：暂未确认
- 是否有审批机制：暂未确认
- 是否有安全白名单：从 `task4` 提交信息看应当存在，待代码确认
- 是否有文件写入限制：从 `task4` 提交信息看应当存在，待代码确认
- 是否有审计日志：暂未确认
- 是否有历史任务：程序提示支持 `history`，待后续确认实现方式

### 当前缺失能力初步判断

预计后续需要补充或确认：

- 统一工具注册
- Agent Loop 的具体实现说明
- Trace 记录
- Session 隔离
- 自动评测任务
- 攻击测试集
- 最终 PDF 报告

### 今日结论

第 1 天目标已完成：已从 `task4` 创建最终开发分支 `summer-exam-safe-agent`，并确认 `agent_main.py` 可以正常启动 Task4 Agent。

### 明日计划

整理当前已有工具，形成 `docs/tool_inventory.md`，重点确认工具名称、功能、参数、风险等级和是否需要审批。