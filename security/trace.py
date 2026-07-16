import json
import time
from datetime import datetime
import os

TRACE_FILE = "logs/trace.jsonl"

def start_trace(task: str) -> str:
    """开始一次任务追踪，返回 trace_id"""
    os.makedirs("logs", exist_ok=True)

    trace_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    record = {
        "trace_id": trace_id,
        "phase": "start",
        "time": datetime.now().isoformat(timespec="seconds"),
        "task": task
    }

    with open(TRACE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return trace_id

def trace_step(trace_id: str, step: int, tool: str, args: dict, result: str, duration: float):
    """记录一步工具调用"""
    record = {
        "trace_id": trace_id,
        "phase": "step",
        "time": datetime.now().isoformat(timespec="seconds"),
        "step": step,
        "tool": tool,
        "args": args,
        "result": result[:200],
        "duration_ms": round(duration * 1000, 1)
    }

    with open(TRACE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

def end_trace(trace_id: str, total_steps: int, total_duration: float):
    """结束任务追踪"""
    record = {
        "trace_id": trace_id,
        "phase": "end",
        "time": datetime.now().isoformat(timespec="seconds"),
        "total_steps": total_steps,
        "total_duration_ms": round(total_duration * 1000, 1)
    }

    with open(TRACE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")