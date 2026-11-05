"""
线程 / 进程 入门教学（含与 asyncio 的对比）
============================================================
目标：搞懂 Python 并发三件套——asyncio / threading / multiprocessing——
分别在什么场景用，以及为什么（关键：GIL）。

运行：python test_thread_process.py
每节都打印耗时，方便你直观看到「线程 vs 进程」「GIL 的坑」。

先记住三句话：
  1) asyncio 单线程协作式，适合 I/O 密集 + 海量连接，最轻量但不并行；
  2) threading 多线程受 GIL 限制，I/O 等待时有用，CPU 活不能并行；
  3) multiprocessing 多进程各带一把 GIL，能真并行，专治 CPU 密集。
============================================================
"""

import asyncio
import time
import threading
import multiprocessing as mp
import concurrent.futures as cf


# 纯 CPU 活：大数求和。用来观察 GIL 与多核差异。
# ⚠️ 必须在模块顶层定义：macOS 用 spawn 启动子进程时会重新 import 本模块，
#    目标函数必须可被 pickle（顶层函数才行）。
def cpu_task(n):
    return sum(i * i for i in range(n))


# 每段 CPU 活的规模。调大一点，才能让「多进程并行」的收益盖过进程启动开销
# （否则会出现「多进程比串行还慢」的假象，那只是 spawn 太贵，不是并行没用）。
WORKLOAD = 8_000_000


# ───────────────────────────────────────────────────────────
# 第 0 节：同步基准（CPU 密集串行）
# ────────────────────────────────────────────────────────────
def demo_sync_cpu():
    print("\n[0] 同步基准：串行做 4 段 CPU 活")
    t0 = time.perf_counter()
    for _ in range(4):
        cpu_task(WORKLOAD)
    print(f"  串行耗时 {time.perf_counter() - t0:.2f}s（后面多线程/多进程都跟它比）")


# ───────────────────────────────────────────────────────────
# 第 1 节：threading —— I/O 并发（有用）
# ────────────────────────────────────────────────────────────
def demo_thread_io():
    print("\n[1] threading · I/O 并发：3 个线程各 sleep 1s")
    t0 = time.perf_counter()

    def job(n):
        time.sleep(1)              # I/O 等待时 GIL 让出，别的线程能跑
        print(f"  线程 {n} 完成")

    ts = [threading.Thread(target=job, args=(i,)) for i in range(3)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  耗时 {time.perf_counter() - t0:.2f}s（≈1s，而非 3s → 并发成功）")


# ───────────────────────────────────────────────────────────
# 第 2 节：threading —— GIL 陷阱（CPU 活不并行！）
# ────────────────────────────────────────────────────────────
def demo_thread_cpu():
    print("\n[2] threading · GIL 陷阱：4 个线程干 CPU 活")
    data = (2_000_000, 2_000_000, 2_000_000, 2_000_000)

    t0 = time.perf_counter()
    for n in data:
        cpu_task(n)                # 串行
    serial = time.perf_counter() - t0

    def job(n):
        cpu_task(n)

    t0 = time.perf_counter()
    ts = [threading.Thread(target=job, args=(n,)) for n in data]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    parallel = time.perf_counter() - t0

    print(f"  串行 {serial:.2f}s  vs  4 线程 {parallel:.2f}s")
    print("  → 几乎没变快！因为 GIL：同一时刻只有一个线程在跑 Python 字节码。")


# ───────────────────────────────────────────────────────────
# 第 3 节：multiprocessing —— CPU 并行（真·多核）
# ────────────────────────────────────────────────────────────
def demo_multiprocessing():
    print("\n[3] multiprocessing · CPU 并行：Pool 跑 4 段 CPU 活")
    n_proc = min(4, mp.cpu_count())   # 只开 4 个进程，避免 spawn 启动开销过大
    t0 = time.perf_counter()
    # Pool 里每个进程一把 GIL → 真并行；进程数限制在工作量规模内才划算
    with mp.Pool(n_proc) as p:
        p.map(cpu_task, [WORKLOAD] * 4)
    print(f"  多进程耗时 {time.perf_counter() - t0:.2f}s "
          f"（对比第 0 节串行，应明显更快；进程数={n_proc}）")


# ───────────────────────────────────────────────────────────
# 第 4 节：混合 —— asyncio 主循环 + 进程池跑 CPU 重活
# ────────────────────────────────────────────────────────────
async def demo_hybrid():
    print("\n[4] 混合：asyncio 管 I/O，CPU 重活丢给 ProcessPoolExecutor")
    loop = asyncio.get_running_loop()
    t0 = time.perf_counter()
    # run_in_executor 把阻塞/CPU 函数交给进程池，事件循环不卡
    res = await asyncio.gather(
        loop.run_in_executor(cf.ProcessPoolExecutor(), cpu_task, WORKLOAD),
        loop.run_in_executor(cf.ProcessPoolExecutor(), cpu_task, WORKLOAD),
    )
    print(f"  结果={res}，耗时 {time.perf_counter() - t0:.2f}s")
    print("  → 实战最常见：主循环跑异步 I/O，重计算丢进程池并行。")


def run_all():
    demo_sync_cpu()
    demo_thread_io()
    demo_thread_cpu()
    demo_multiprocessing()
    asyncio.run(demo_hybrid())

    print("\n========== 选型口诀 ==========")
    print("  算得多(CPU)      → 多进程 multiprocessing")
    print("  等得多+连接海量  → asyncio")
    print("  等得多+用阻塞库  → threading")
    print("  既要 I/O 又要算  → asyncio 主循环 + 进程池 run_in_executor")
    print("================================")


if __name__ == "__main__":
    # ⚠️ 多进程在 macOS/Windows 用 spawn 启动子进程，必须放 __main__ 守卫里，
    #    否则子进程会递归 import 导致无限 fork / 报错。
    run_all()
