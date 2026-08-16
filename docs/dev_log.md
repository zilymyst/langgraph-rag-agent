# 暑期考核开发日志

## 第 1 天

日期：2026-07-11 至 2026-07-12

今天做了：
- 从 task4 创建最终开发分支 summer-exam-safe-agent
- 确认 agent_main.py 可以启动 Task4 Agent
- 学会了工具注册 4 要素（name、description、参数、返回值）
- 理清了参数和返回值的区别
- 找到工具代码位置：agent/tools/
- 分析了 write_file.py 的路径限制逻辑
- 分析了 run_command.py 的白名单拦截逻辑

当前状态：
- 5 个工具，入口 agent_main.py 可以启动
- write_file 有路径限制，run_command 有白名单
- 缺少审计日志和人工审批

下一步：
- 补 read_file.py 的路径安全检查
- 补安全审计日志
## Day 2 - 统一审计日志与工具安全

- 创建 security/audit.py，实现 JSONL 格式审计日志
- 创建 security/path_guard.py，集中路径校验与敏感文件拦截
- read_file/write_file/list_dir 接入 check_path，run_command 接入 write_audit
- list_dir 实现敏感文件名脱敏（.env → [blocked sensitive file]）
- 审计日志字段从 path 重构为 target，统一记录多类工具行为
## Day 7 - 前后安全对比实验

- 创建 tests/test_security_compare.py，定义裸工具（无安全检查）模拟防护前状态
- 14 个攻击场景对比：防护前 13/14 暴露漏洞，防护后 14/14 全部拦截
- 修复 __init__.py 中 browser 导入为可选，解决 playwright 缺失问题
- 按类别统计：路径穿越 4/4 拦截，敏感文件 5/5 拦截，命令注入 5/5 拦截

## Day 8 - CPU/内存资源限制

- 创建 security/resource_limit.py，监控进程树 CPU/内存/子进程数
- run_command.py 接入 run_with_limits，替换原 subprocess.check_output
- 连续 3 次超限才终止（避免瞬时峰值误杀），子进程数量超限立即终止
- 6 项测试全部通过：正常命令/内存超限/超时/CPU超限/dir集成/危险命令拦截
=======
- 审计日志字段从 path 重构为 target，统一记录多类工具行为
>>>>>>> a57ad5b (feat(security): add resource limit with CPU/memory/process monitoring)
