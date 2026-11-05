"""
asyncio 入门教学（基础用法 + 面试高频进阶）
============================================================
目标：从「完全不会多协程」到「能应付大多数 asyncio 面试题」。

运行：python test_asyncio.py
每个小节的 demo 都会打印耗时，方便你直观看到「并发」vs「串行」的差别。

核心概念先记住三句话：
  1) async def 定义的是「协程函数」，调用它不会执行，只返回一个协程对象；
  2) await 表示「这里可能要等，先去干别的」—— 这是并发的关键；
  3) asyncio.run(coro) 负责把协程丢进事件循环里跑起来（程序入口）。

第 0~4 节是地基；第 5~9 节是面试/笔试最常被问到的进阶用法。
============================================================
"""

import asyncio
import time


# ───────────────────────────────────────────────────────────
# 第 0 节：同步阻塞 vs 异步非阻塞（先建立直觉）
# ────────────────────────────────────────────────────────────
def demo_sync():
    """time.sleep 是「真睡觉」：线程被占住，什么事都干不了。"""
    print("\n[0.1] 同步：3 个任务各睡 1s，串行 = 约 3s")
    t0 = time.perf_counter()
    for i in range(3):
        time.sleep(1)          # 阻塞当前线程，CPU 干等
        print(f"  任务{i} 完成")
    print(f"  耗时 {time.perf_counter() - t0:.2f}s")


async def demo_async_sleep():
    """asyncio.sleep 是「让出控制权」：睡的时候事件循环去跑别的协程。"""
    print("\n[0.2] 异步：3 个协程各睡 1s，但顺序 await = 仍串行")
    t0 = time.perf_counter()
    await asyncio.sleep(1)
    await asyncio.sleep(1)
    await asyncio.sleep(1)
    print(f"  顺序 await 3 次 = {time.perf_counter() - t0:.2f}s "
          f"（还是串行，因为是一个接一个等）")


# ───────────────────────────────────────────────────────────
# 第 1 节：第一个协程 + asyncio.run
# ────────────────────────────────────────────────────────────
async def hello(name):
    await asyncio.sleep(1)     # 模拟 1s 的 IO（网络/磁盘）
    print(f"  你好 {name}")


async def demo_basic():
    print("\n[1] 第一个协程")
    await hello("A")           # 直接 await 一个协程


# ───────────────────────────────────────────────────────────
# 第 2 节：并发跑多个协程 —— asyncio.gather（最高频）
# ────────────────────────────────────────────────────────────
async def worker(name, sec):
    await asyncio.sleep(sec)
    print(f"  {name} 完成（耗时 {sec}s）")
    return name                # gather 会收集每个协程的返回值


async def demo_gather():
    print("\n[2] asyncio.gather：把多个协程一起并发跑")
    t0 = time.perf_counter()
    # gather 接收多个「可等待对象」，并发执行，返回它们的结果列表
    results = await asyncio.gather(
        worker("A", 1),
        worker("B", 2),
        worker("C", 1),
    )
    print(f"  全部完成，结果={results}，总耗时 {time.perf_counter() - t0:.2f}s")
    print("  → 注意：最长那个是 2s，所以总耗时≈2s 而不是 1+2+1=4s（这就是并发）")


# ───────────────────────────────────────────────────────────
# 第 3 节：asyncio.create_task —— 手动「点火」并持有引用
# ────────────────────────────────────────────────────────────
async def demo_create_task():
    print("\n[3] create_task：先把协程「挂上」事件循环，再统一等")
    t0 = time.perf_counter()

    # create_task 立刻返回一个 Task（已排进事件循环，开始跑了）
    ta = asyncio.create_task(worker("A", 1))
    tb = asyncio.create_task(worker("B", 2))

    # 到这里 A、B 已经在并发跑了，下面才去 await 它们
    await ta
    await tb
    print(f"  总耗时 {time.perf_counter() - t0:.2f}s")
    print("  ⚠️ 必须持有 Task 引用（如 ta/tb）：若没人引用，"
          "Task 可能被回收导致『没在跑』的诡异 bug。")


# ───────────────────────────────────────────────────────────
# 第 4 节：基础常见坑（能避开就够应付大多数题）
# ────────────────────────────────────────────────────────────
async def demo_pitfalls():
    print("\n[4] 基础常见坑")
    print("  坑1：await 不等于自动并发。连续写多个 await 是『一个等完再下一个』，")
    print("       要并发必须交给 gather / create_task 先把协程排进事件循环。")
    print("  坑2：必须持有 Task 引用。create_task 返回的 Task 若没变量接住，")
    print("       可能被垃圾回收，协程根本不会执行（见第 3 节）。")
    print("  坑3：gather 中任一协程抛异常会整体抛出；")
    print("       想『一个挂了其他照跑』可加 return_exceptions=True（见第 8 节）。")


# ───────────────────────────────────────────────────────────
# 第 5 节：asyncio.Semaphore —— 限制并发数（爬虫/限流，笔试高频）
# ────────────────────────────────────────────────────────────
async def demo_semaphore():
    print("\n[5] asyncio.Semaphore：限制同时跑的任务数（如爬虫并发上限）")
    sem = asyncio.Semaphore(2)      # 任意时刻最多 2 个在干活

    async def limited(name, sec):
        async with sem:             # 进入才占用一个名额
            print(f"  {name} 占用名额开始（并发<=2）")
            await asyncio.sleep(sec)
            print(f"  {name} 释放名额结束")

    t0 = time.perf_counter()
    await asyncio.gather(*(limited(c, 1) for c in "ABCDEF"))  # 6 个任务
    print(f"  总耗时 {time.perf_counter() - t0:.2f}s "
          f"（6 个各 1s，但每批最多 2 个 → 3 批 ≈ 3s 而非 6s）")


# ───────────────────────────────────────────────────────────
# 第 6 节：asyncio.Queue —— 生产者-消费者（高频）
# ────────────────────────────────────────────────────────────
async def demo_queue():
    print("\n[6] asyncio.Queue：生产者-消费者模型")
    q = asyncio.Queue(maxsize=3)   # 满 3 个就背压，生产者要等

    async def producer():
        for i in range(5):
            await q.put(i)         # 队列满时这里会自动让出，等消费者取走
            print(f"  生产 {i}")
        await q.put(None)          # 结束信号

    async def consumer():
        while True:
            item = await q.get()   # 队列空时自动让出，等有货
            if item is None:
                q.task_done()
                break
            print(f"  消费 {item}")
            q.task_done()

    await asyncio.gather(producer(), consumer())


# ───────────────────────────────────────────────────────────
# 第 7 节：超时与取消（wait_for / task.cancel）
# ────────────────────────────────────────────────────────────
async def slow(sec):
    await asyncio.sleep(sec)
    return "done"


async def demo_timeout_cancel():
    print("\n[7] 超时与取消")
    # 7.1 超时：给协程加时间上限
    try:
        await asyncio.wait_for(slow(3), timeout=1)
    except asyncio.TimeoutError:
        print("  wait_for：任务超过 1s 被自动取消，抛出 TimeoutError")

    # 7.2 手动取消
    t = asyncio.create_task(slow(5))
    await asyncio.sleep(0.3)
    t.cancel()                     # 请求取消
    try:
        await t
    except asyncio.CancelledError:
        print("  cancel()：任务被取消，抛出 CancelledError（可捕获做清理）")


# ───────────────────────────────────────────────────────────
# 第 8 节：错误处理与「谁先完先处理」
# ────────────────────────────────────────────────────────────
async def maybe_fail(name, sec, fail):
    await asyncio.sleep(sec)
    if fail:
        raise ValueError(f"{name} 失败")
    return name


async def demo_errors():
    print("\n[8] 错误处理：return_exceptions / as_completed")
    # 8.1 一个挂了其他照跑：异常作为结果元素返回，不中断
    results = await asyncio.gather(
        maybe_fail("A", 0.3, False),
        maybe_fail("B", 0.3, True),
        return_exceptions=True,
    )
    print(f"  return_exceptions=True → 结果={results}（异常也作为元素，不抛）")

    # 8.2 谁先完成先处理（爬虫边下边存）
    tasks = [asyncio.create_task(maybe_fail(c, 0.3, False)) for c in "ABC"]
    order = []
    for coro in asyncio.as_completed(tasks):
        order.append(await coro)
    print(f"  as_completed → 完成顺序={order}（按实际结束先后，而非提交顺序）")


# ───────────────────────────────────────────────────────────
# 第 9 节：asyncio.to_thread —— 在异步里跑同步阻塞函数
# ────────────────────────────────────────────────────────────
def blocking_io(x):
    time.sleep(1)                 # 这是真·同步阻塞！但放在线程里就不卡事件循环
    return x * 2


async def demo_to_thread():
    print("\n[9] asyncio.to_thread：把同步阻塞函数丢到线程池跑，不卡事件循环")
    t0 = time.perf_counter()
    results = await asyncio.gather(
        asyncio.to_thread(blocking_io, 1),
        asyncio.to_thread(blocking_io, 2),
        asyncio.to_thread(blocking_io, 3),
    )
    print(f"  三个同步函数并发跑完，结果={results}，"
          f"耗时≈{time.perf_counter() - t0:.2f}s（并发而非 3s）")


async def main():
    # 第 0 节的同步 demo 是普通函数，直接调用即可
    demo_sync()
    await demo_async_sleep()

    # 第 1~9 节都是协程，用 asyncio.run 启动 main 后内部 await
    await demo_basic()
    await demo_gather()
    await demo_create_task()
    await demo_pitfalls()
    await demo_semaphore()
    await demo_queue()
    await demo_timeout_cancel()
    await demo_errors()
    await demo_to_thread()

    print("\n✅ 全部 demo 结束。重点：gather/create_task（并发）、"
          "Semaphore/Queue（控制）、wait_for/cancel（超时取消）、to_thread（混合同步）。")


if __name__ == "__main__":
    asyncio.run(main())
