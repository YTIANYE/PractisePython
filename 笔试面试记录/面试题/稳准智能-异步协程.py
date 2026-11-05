"""
方案2：拓扑排序 + 入度计数 + 惰性 spawn（稳准智能面试题·异步协程）

------------------------------------------------------------------
与方案1（稳准智能-异步协程-方案1-直接await.py）解决同一题：
  DAG 依赖 A→B,C→D,E，依赖满足即并发执行，整体约 3s 跑完。

本方案思路（更工程化）：
  1) 由依赖表算出每个节点的入度 indeg，并建反向边 children（谁依赖我）；
  2) 只 spawn 入度为 0 的起点（这里只有 A）；
  3) 某节点跑完 → 它的下游 indeg 各 -1，减到 0 说明依赖到齐 → 立刻 spawn 下游；
  4) 收尾时循环 gather 已派发的任务集，直到没有新任务。

=========== 两种方案对比 ===========
维度            方案1(直接 await task)        方案2(拓扑 + 任务集)
调度时机        启动时建全部 worker         仅起点先起，依赖满足才 spawn 下游
等待机制        await 前置 task 本身        入度计数判断「依赖是否到齐」
完成判定        gather 所有 task，天然不漏  gather 所有 task（循环）
多汇点(D/E)     天然覆盖                     天然覆盖
异常时          立即抛出，可见               立即抛出，可见（已修原 Event 假死坑）
通用性          支持任意 DAG                 自动找入度0起点，更自然
面试观感        直白、代码少                 工程化，更讨好(但坑要能指出并修)

方案1→2 的演进坑（已修复）：原写法用 asyncio.Event 做收尾等待，有两个问题：
  1) 多汇点容易只 await 单个节点而提前返回（应 gather 全部）；
  2) 某节点 run 抛异常时 Event 不会被 set，下游 wait() 永久挂起(假死)。
本方案去掉 Event，改为 gather 已派发的任务集——异常直接向上抛、未派发的下游
本就不进 tasks，收尾不会被拖死；并用 while 循环解决「惰性 spawn 导致 gather
只抓到快照」的问题。
------------------------------------------------------------------
"""

import asyncio
from collections import defaultdict

async def run(name, sec=1):
    await asyncio.sleep(sec)           # 真正干活
    print(f"done {name}")

async def main():
    deps = {"A": [], "B": ["A"], "C": ["A"], "D": ["B", "C"], "E": ["C"]}
    indeg = {k: len(v) for k, v in deps.items()}
    children = defaultdict(list)
    for k, vs in deps.items():
        for v in vs:
            children[v].append(k)      # 反向边：依赖 → 我

    tasks = set()                      # 持引用，防 task 被 GC 回收

    def spawn(coro):
        t = asyncio.create_task(coro)
        tasks.add(t)
        t.add_done_callback(tasks.discard)

    async def node(k):
        await run(k)                   # 任一节点异常会经下方 gather 向上抛出
        # 只有成功后下游依赖才 -1；失败则本节点 task 异常，下游不会被 spawn
        for c in children[k]:
            indeg[c] -= 1              # 剥掉一条依赖
            if indeg[c] == 0:          # 依赖全到 → 立刻开跑
                spawn(node(c))

    for k in deps:                     # 入度为 0 的先起（这里只有 A）
        if indeg[k] == 0:
            spawn(node(k))

    # 等「所有已派发的任务」真正结束：
    # 用循环而非一次性 gather——因为下游任务是惰性 spawn 的，gather 会在调用瞬间
    # 对 tasks 做快照，抓不到之后才加入的 B/C/D/E。每轮 gather 当前在册任务，
    # 它们完成时通过回调 spawn 下游并把自己从 set 移除；set 空即全树跑完。
    # ① 多汇点(D、E)天然覆盖；② 某节点失败 → gather 直接抛异常，不会永久挂起。
    while tasks:
        await asyncio.gather(*tasks)

asyncio.run(main())

