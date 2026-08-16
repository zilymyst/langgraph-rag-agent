import subprocess
import time

import psutil

from security.audit import write_audit

# ===== 资源限制默认值 =====
MAX_CPU_PERCENT = 80      # 进程树 CPU 使用率上限（%）
MAX_MEMORY_MB = 200       # 进程树内存使用上限（MB）
MAX_CHILDREN = 5          # 子进程数量上限（防止 fork bomb）
MONITOR_INTERVAL = 0.1    # 监控检查间隔（秒）
STRIKE_LIMIT = 3          # 连续超限次数上限（避免瞬时峰值误杀）
GRACE_PERIOD = 2.0        # 启动宽限期（秒）：此期间跳过 CPU 检查，避免冷启动峰值误杀

def kill_process_tree(proc: psutil.Process):
    """终止进程及其所有子进程"""
    try:
        for child in proc.children(recursive=True):
            child.kill()
        proc.kill()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass

def _get_tree_memory_mb(proc: psutil.Process) -> float:
    """获取进程树（主进程 + 所有子进程）的总内存（MB）"""
    total = proc.memory_info().rss / (1024 * 1024)
    for child in proc.children(recursive=True):
        try:
            total += child.memory_info().rss / (1024 * 1024)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return total

def _get_tree_cpu_percent(
    proc: psutil.Process,
    interval: float,
    child_procs: dict,
) -> float:
    """
    获取进程树（主进程 + 所有子进程）的总 CPU 使用率。

    关键点：child_procs 是 pid -> psutil.Process 的字典，
    跨轮次复用同一个 Process 对象，否则 cpu_percent() 的基线会丢失。

    - 主进程用 cpu_percent(interval) 阻塞采样
    - 子进程第一次出现时存入 child_procs 并建立基线
    - 已有基线的子进程用 cpu_percent(interval=None) 非阻塞采样
    """
    # 主进程 CPU（阻塞 interval 秒）
    total = proc.cpu_percent(interval=interval)

    # 获取当前子进程列表
    current_children = proc.children(recursive=True)
    current_pids = {c.pid for c in current_children}

    # 清理已结束的子进程
    for pid in list(child_procs.keys()):
        if pid not in current_pids:
            del child_procs[pid]

    # 新发现的子进程：存入字典并建立基线
    for child in current_children:
        if child.pid not in child_procs:
            child_procs[child.pid] = child
            child_procs[child.pid].cpu_percent(interval=0)  # 建立基线

    # 已有基线的子进程：非阻塞采样
    for pid, child_proc in list(child_procs.items()):
        if pid in current_pids:
            try:
                total += child_proc.cpu_percent(interval=None)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                del child_procs[pid]

    return total

def run_with_limits(
    command: str,
    timeout: int = 10,
    max_cpu: float = MAX_CPU_PERCENT,
    max_memory: float = MAX_MEMORY_MB,
    max_children: int = MAX_CHILDREN,
):
    """
    执行命令并监控资源使用。
    如果 CPU、内存或子进程数量超限，终止进程并返回违规信息。

    参数:
        command:     要执行的命令字符串
        timeout:     最大执行时间（秒）
        max_cpu:     CPU 使用率上限（%）
        max_memory:  内存使用上限（MB）
        max_children: 子进程数量上限

    返回:
        (stdout, violation)
        - stdout:    命令的标准输出（已去首尾空白）
        - violation: 超限原因字符串；None 表示正常结束
    """
    proc = subprocess.Popen(
        command,
        shell=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # 用 psutil 包装子进程，方便读取资源信息
    try:
        psutil_proc = psutil.Process(proc.pid)
    except psutil.NoSuchProcess:
        # 进程瞬间结束（比如命令不存在）
        stdout, _ = proc.communicate()
        return stdout.strip(), None

    # 第一次调用 cpu_percent 返回 0.0，仅建立基线
    psutil_proc.cpu_percent(interval=0)

    violation = None
    start_time = time.time()
    cpu_strikes = 0   # CPU 连续超限计数
    mem_strikes = 0   # 内存连续超限计数
    child_procs = {}  # pid -> psutil.Process（持久化，保持 cpu_percent 基线）

    while True:
        # ---- 1. 进程是否已自然结束 ----
        if proc.poll() is not None:
            break

        # ---- 2. 超时检查 ----
        elapsed = time.time() - start_time
        if elapsed > timeout:
            kill_process_tree(psutil_proc)
            violation = f"执行超时（>{timeout}s）"
            write_audit("resource_limit", command, False, violation)
            break

        # ---- 3. CPU / 内存 / 子进程数 检查 ----
        try:
            cpu = _get_tree_cpu_percent(psutil_proc, MONITOR_INTERVAL, child_procs)
            children = psutil_proc.children(recursive=True)
            mem_mb = _get_tree_memory_mb(psutil_proc)

            # CPU：宽限期后才判超限（Python 冷启动有 CPU 峰值，避免误杀）
            if elapsed > GRACE_PERIOD:
                if cpu > max_cpu:
                    cpu_strikes += 1
                    if cpu_strikes >= STRIKE_LIMIT:
                        kill_process_tree(psutil_proc)
                        violation = f"CPU 超限: {cpu:.1f}% > {max_cpu}%（连续 {cpu_strikes} 次）"
                        write_audit("resource_limit", command, False, violation)
                        break
                else:
                    cpu_strikes = 0
            else:
                # 宽限期内：重置计数，不处罚
                cpu_strikes = 0

            # 内存：连续 STRIKE_LIMIT 次超限才终止
            if mem_mb > max_memory:
                mem_strikes += 1
                if mem_strikes >= STRIKE_LIMIT:
                    kill_process_tree(psutil_proc)
                    violation = f"内存超限: {mem_mb:.1f}MB > {max_memory}MB（连续 {mem_strikes} 次）"
                    write_audit("resource_limit", command, False, violation)
                    break
            else:
                mem_strikes = 0

            # 子进程数量：立即终止（fork bomb 必须快速响应）
            if len(children) > max_children:
                kill_process_tree(psutil_proc)
                violation = f"子进程过多: {len(children)} > {max_children}"
                write_audit("resource_limit", command, False, violation)
                break
        except psutil.NoSuchProcess:
            # 进程在检查过程中结束了
            break

    # 进程已结束（自然结束或被终止），读取输出
    try:
        stdout, _ = proc.communicate(timeout=3)
    except Exception:
        stdout = ""

    return stdout.strip() if stdout else "", violation