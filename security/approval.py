from security.audit import write_audit

# 工具风险等级声明
TOOL_RISK = {
    "list_dir": "low",
    "read_file": "low",
    "write_file": "medium",
    "run_command": "high",
    "browser": "medium",
}

def need_approval(tool_name: str) -> bool:
    level = TOOL_RISK.get(tool_name, "medium")
    return level in ("medium", "high")

def ask_approval(tool_name: str, args: dict) -> bool:
    target = args.get("path") or args.get("command") or args.get("url") or str(args)
    print(f"\n[审批] {tool_name} (风险等级: {TOOL_RISK.get(tool_name, 'medium')})")
    print(f"       目标: {target}")

    try:
        confirm = input("       是否允许执行？ (y/n): ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\n[审批] 输入异常，默认拒绝")
        confirm = "n"

    approved = confirm == "y"
    write_audit("approval", target, approved, f"{'approved' if approved else 'rejected'}: {tool_name}")
    return approved