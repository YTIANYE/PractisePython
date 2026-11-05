"""
模拟题：模块构建调度器（asyncio 依赖调度）
============================================================
【背景】
某项目有 6 个模块需要「异步编译」。每个模块有前置依赖，且编译耗时不同。
依赖全部完成前，模块不能开始；依赖满足即可并发编译。

【依赖表】 tasks：key 依赖 value 列表（即「我」要在这些模块之后才能编）
    A: 无
    B: A
    C: A
    D: B, C
    E: C
    F: D, E

【耗时表】 times：每个模块编译所需的秒数
    A:1  B:2  C:1  D:3  E:1  F:1

【要求】
1. 用 asyncio 实现：前置全部完成前，模块不能开始（拓扑 / await 前置）。
2. 每个模块用 asyncio.sleep(耗时) 模拟编译，打印 "<模块> start" 和 "<模块> end"。
3. 程序结束打印 "总耗时 X.XXs"。
4. 正确并发时总耗时应为 7.00s（关键路径 A→B,C→D,E→F：1+2+3+1=7）。

【验收】
- 总耗时接近 7s，而不是 1+2+1+3+1+1=9s（9s 说明没并发、串行化了）；
- 顺序正确：A 早于 B/C，D/E 早于 F，B 与 C 不必分先后。

【加分项】
加一个「最多同时编译 2 个模块」的并发上限（asyncio.Semaphore）：
即使依赖满足，同时跑的也不能超过 2 个。此时总耗时仍是 7s，
但任意时刻未配对的 start/end 不超过 2 个。

【本文件内容】
- run()             ：基础版答案（依赖满足即并发）
- run_with_limit()  ：加分项答案（Semaphore 限并发）
- __main__          ：分别运行两版并打印总耗时，便于对照验收
============================================================
"""

import asyncio
import time

tasks = {
    "A": [],
    "B": ["A"],
    "C": ["A"],
    "D": ["B", "C"],
    "E": ["C"],
    "F": ["D", "E"],
}

times = {
    "A": 1,
    "B": 2,
    "C": 1,
    "D": 3,
    "E": 1,
    "F": 1,
}


async def run_task(task_name: str, duration: int):
    print(f"{task_name} start")
    await asyncio.sleep(duration)
    print(f"{task_name} end")


# ───────────────────────────────────────────────────────────
# 基础版：依赖满足即并发（你的写法一，已清理）
#   - 去掉了没被读取的 finish 字典
#   - 参数 time 改名为 duration，避免遮蔽内置 time 模块
# ────────────────────────────────────────────────────────────
async def run(tasks, times):
    running = {}          # 任务名 -> Task 对象，提前建好所有 worker

    async def worker(task_name):
        for pre in tasks[task_name]:
            await running[pre]          # 等前置 Task 跑完
        await run_task(task_name, times[task_name])

    for name in tasks:
        running[name] = asyncio.create_task(worker(name))

    await asyncio.gather(*running.values())
    print("所有任务都已经完成")


# ───────────────────────────────────────────────────────────
# 加分项：asyncio.Semaphore 限制同时执行的任务数
#   思路：依赖仍由 `await running[pre]` 保证；只有「真正开工」
#   （async with sem 包裹的 run_task）才占用一个并发名额。
#   即使依赖已满足，同时跑的任务也不会超过 max_concurrent 个。
# ────────────────────────────────────────────────────────────
async def run_with_limit(tasks, times, max_concurrent=2):
    sem = asyncio.Semaphore(max_concurrent)
    running = {}

    async def worker(task_name):
        for pre in tasks[task_name]:
            await running[pre]          # 依赖顺序不变
        async with sem:                 # 进入才开工，最多 max_concurrent 个同时跑
            await run_task(task_name, times[task_name])

    for name in tasks:
        running[name] = asyncio.create_task(worker(name))

    await asyncio.gather(*running.values())
    print(f"所有任务都已经完成（并发上限={max_concurrent}）")


if __name__ == "__main__":
    print("=== 基础版（不限并发）===")
    t0 = time.time()
    asyncio.run(run(tasks, times))
    print(f"总耗时: {time.time() - t0:.2f}s\n")

    print("=== 加分项（最多同时 2 个）===")
    t0 = time.time()
    asyncio.run(run_with_limit(tasks, times, 2))
    print(f"总耗时: {time.time() - t0:.2f}s")
