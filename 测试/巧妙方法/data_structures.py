"""数据结构技巧：大根堆与队列。"""


def heap_demo() -> None:
    """大根堆的使用（heapq 默认是小根堆，取负数来模拟大根堆）。"""
    import heapq
    nums = [1, 3, 5, 7, 9]
    q = [(-nums[i], i) for i in range(len(nums))]
    heapq.heapify(q)
    print(q)  # [(-9, 4), (-7, 3), (-5, 2), (-3, 1), (-1, 0)]
    print(-q[0][0])  # 9
    heapq.heappush(q, (-nums[3], 3))
    print(q)
    while q[0][1] <= 0:  # 假设我们要弹出索引小于等于 0 的元素
        heapq.heappop(q)
    print(q)
    print(-q[0][0])


def queue_demo() -> None:
    """队列：deque 的入队、左出队、右出队。"""
    from collections import deque
    q = deque()
    q.append(1)
    q.append(2)
    q.append(3)
    print(q)  # deque([1, 2, 3])
    print(q[0])  # 1
    q.popleft()
    print(q)  # deque([2, 3])
    q.pop()
    print(q)  # deque([2])


if __name__ == "__main__":
    heap_demo()
    queue_demo()
