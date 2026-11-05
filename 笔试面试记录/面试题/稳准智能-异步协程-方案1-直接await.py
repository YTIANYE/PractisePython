"""
方案1：直接 await 前置 task 对象（稳准智能面试题·异步协程）

------------------------------------------------------------------
与方案2（稳准智能-异步协程-方案2-拓扑调度.py）解决同一题：
  DAG 依赖 A→B,C→D,E，依赖满足即并发执行，整体约 3s 跑完。

本方案思路（最直白）：
  一开始就把「所有节点」的 worker 协程都用 create_task 挂上事件循环，
  每个 worker 在真正干活前，先 await 它所有前置节点的 Task 对象，
  等前置全部完成才执行自己。依赖关系通过「持有前置 Task 引用并 await」
  隐式表达，不需要额外维护入度 / 事件。

特性速览：
  - 调度时机：启动时一次性建好全部 worker（它们各自卡在 await 前置 上）。
  - 完成判定：await asyncio.gather(*running.values()) 等全部 task，
              天然不漏多汇点（D、E 都在 running 里）。
  - 异常时：某前置 task 抛异常 → 等它的 worker 抛异常 → gather 立即向上抛，可见。
  - 面试观感：代码最少、最易读，但工程化味道不如方案2。

对比方案2：方案2 用入度计数 + 惰性 spawn 下游，更通用（自动找入度0起点、
支持任意 DAG），更贴近生产调度器写法；本方案依赖关系是「写死」的隐式等待。
------------------------------------------------------------------
"""

import asyncio

# 任务依赖表：key 依赖 value 列表（即「我」要在这些前置完成后才能跑）
tasks = {
    "A": [],
    "B": ["A"],
    "C": ["A"],
    "D": ["B", "C"],
    "E": ["C"],
}

finish = {k: False for k in tasks}

# 运行单个任务（用 sleep(1) 模拟 1s 的真实工作）
async def runtask(task):
    await asyncio.sleep(1)
    print(task)          # 模拟调度一个任务
    finish[task] = True
    return True

# 运行所有任务：依赖满足即并发执行
async def run(tasks):
    running = {}         # 任务名 -> Task 对象，提前建好所有 worker

    async def worker(task):
        # 等前置任务完成：running[pre] 是前置节点的 Task 对象，
        # await 会挂起本 worker，直到那个 Task 整体跑完才继续。
        for pre in tasks[task]:
            await running[pre]
        await runtask(task)

    # 一开始就为全部节点挂上协程；它们会各自卡在 await 前置 上，
    # 前置好了才继续，于是 A→B,C→D,E 自然形成拓扑并发。
    for task in tasks:
        running[task] = asyncio.create_task(worker(task))

    # 等所有 worker（含它们内部 await 的前置链）真正结束
    await asyncio.gather(*running.values())
    print("所有任务都已经完成")


if __name__ == "__main__":
    asyncio.run(run(tasks))
