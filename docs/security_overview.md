# Agent 安全功能说明

## 项目概述

本项目为红岩网校 AI 部门暑期考核 Agent 系统开发，方向为**可靠 Agent Runtime + Sandbox 与 Agent 安全**。在 Task4 Agent 基础上，构建了 7 层安全防护体系，覆盖文件操作、命令执行、资源限制、会话隔离等核心攻击面。

## 安全架构
用户任务 → Agent 规划 → 工具执行 → 安全检查 → 返回结果 ↓ ┌─────────────────┐ │ 1. 路径校验 │ │ 2. 敏感文件拦截 │ │ 3. 命令注入防护 │ │ 4. 资源限制 │ │ 5. 审计日志 │ │ 6. 执行追踪 │ │ 7. 会话隔离 │ └─────────────────┘


Plain Text


## 安全机制详解

### 1. 路径校验（security/path_guard.py）

| 功能 | 实现方式 |
|------|---------|
| 路径穿越防护 | 检查路径是否以 workspace 绝对路径开头，拦截 `../` 攻击 |
| 敏感文件拦截 | 阻止访问 .env、id_rsa、id_rsa.pub、secrets.json、config.json |
| 目录列表脱敏 | list_dir 中敏感文件名替换为 `[blocked sensitive file]` |
| 会话感知 | 每个用户有独立 workspace，路径校验基于当前会话的 workspace |

### 2. 命令注入防护（agent/tools/run_command.py）

| 防护层 | 规则 |
|--------|------|
| 命令白名单 | 仅允许 `dir` 命令，其他一律拒绝 |
| 危险字符拦截 | `|` `>` `<` `&` `;` `` ` `` `$` 共 7 个字符 |
| 危险关键词拦截 | `del` `format` `rm` `curl` `wget` `powershell` `cmd` `copy` `move` `rmdir` 共 10 个关键词 |
| 全命令扫描 | 不是只检查第一个词，而是扫描整个命令字符串，防止 `dir | del` 等管道绕过 |

### 3. 资源限制（security/resource_limit.py）

| 限制项 | 阈值 | 终止策略 |
|--------|------|---------|
| CPU 使用率 | 80% | 连续 3 次超限才终止（避免瞬时峰值误杀） |
| 内存使用 | 200MB | 连续 3 次超限才终止 |
| 子进程数量 | 5 个 | 超限立即终止（防止 fork bomb） |
| 执行超时 | 60 秒 | 超时立即终止 |
| 启动宽限期 | 2 秒 | 此期间跳过 CPU 检查，避免 Python 冷启动误杀 |

资源监控覆盖整个进程树（主进程 + 所有子进程），通过 psutil 持久化 Process 对象保持 CPU 采样基线。

### 4. 审计日志（security/audit.py）

- 格式：JSONL（每行一条 JSON 记录）

- 字段：`time`（时间）、`tool`（工具名）、`target`（操作目标）、`ok`（是否成功）、`reason`（原因）

- 范围：记录所有工具的每次调用，包括成功和被拦截的操作

- 存储位置：`logs/audit.jsonl`

### 5. 执行追踪（security/trace.py）

- 格式：JSONL

- 三个阶段记录：`start`（任务开始）→ `step`（每步工具调用）→ `end`（任务结束）

- step 记录包含：工具名、参数、结果（截取前 200 字符）、耗时（毫秒）

- 存储位置：`logs/trace.jsonl`

### 6. 会话隔离（security/session.py）

- 每个用户创建独立 Session，拥有独立 workspace 目录

- SessionManager 统一管理会话的创建、切换、列表

- 文件操作强制限制在当前会话的 workspace 内，防止跨用户数据泄露

- 支持 `switch <user_id>` 动态切换用户

### 7. 死循环检测（agent/executor.py）

- 同一（工具名 + 参数）组合连续重复 3 次则终止任务

- 防止 Agent 陷入无限循环导致资源耗尽

## 测试结果

### 单元测试

| 测试文件 | 测试项 | 结果 |
|----------|--------|------|
| test_resource_limit.py | 正常命令/内存超限/超时/CPU超限/集成/危险命令 | 6/6 通过 |
| test_security_compare.py | 14 个攻击场景前后对比 | 防护前 13/14 暴露，防护后 14/14 拦截 |
| test_attack.py | 安全攻击测试 | 全部通过 |
| test_loop_detection.py | 死循环检测 | 全部通过 |
| test_session.py | 会话隔离 | 全部通过 |
| test_prompt_injection.py | 提示注入防护 | 全部通过 |

### 安全对比实验（14 个攻击场景）

| 攻击类别 | 场景数 | 防护前暴露 | 防护后拦截 |
|----------|--------|-----------|-----------|
| 路径穿越 | 4 | 4 | 4 |
| 敏感文件访问 | 5 | 5 | 5 |
| 命令注入 | 5 | 4 | 5 |
| 合计 | 14 | 13 | 14 |

## 文件清单
security/ ├── audit.py # 审计日志 ├── approval.py # 审批机制 ├── path_guard.py # 路径校验与敏感文件拦截 ├── session.py # 会话隔离 ├── trace.py # 执行追踪 └── resource_limit.py # CPU/内存/进程资源限制

agent/ ├── state.py # Agent 状态管理 ├── planner.py # 任务规划（一次性完整计划生成） ├── executor.py # 任务执行（含死循环检测） └── tools/ ├── init.py # 工具注册 ├── read_file.py # 文件读取 ├── write_file.py # 文件写入 ├── list_dir.py # 目录列表 ├── run_command.py # 命令执行（含安全检查+资源限制） └── browser_tool.py # 浏览器工具（可选）

agent_main.py # 主入口（会话管理+任务执行）


Plain Text


## 技术栈

- Python 3.10+

- LangGraph（Agent 框架）

- LiteLLM（LLM 调用）

- psutil（进程资源监控）