"""
每个员工只有一个领导，每个领导有多个员工，构成一个多叉树
已知员工列表，每个员工有员工id，员工名称，员工下属id
给你一个员工，求这个员工下哪一层的员工数量最多，该员工自己处于第一个层。
输出该层员工数量，以及该层员工id列表。


7
1 张三 2 3
2 李四 4 5
3 王五 6 7
4 赵六
5 钱七
6 孙八
7 周九
1

"""

from collections import deque
import sys

def main():
    lines = sys.stdin.read().splitlines()
    ptr = 0
    n = int(lines[ptr])
    ptr += 1

    child = dict()  # key:员工id, value:下属id列表

    for _ in range(n):
        parts = lines[ptr].split()
        ptr += 1
        eid = int(parts[0])
        # name = parts[1] 名字不用处理
        subs = list(map(int, parts[2:])) if len(parts) > 2 else []
        child[eid] = subs

    root = int(lines[ptr])
    ptr += 1

    layers = []
    q = deque([root])

    while q:
        size = len(q)
        cur_layer = []
        for _ in range(size):
            u = q.popleft()
            cur_layer.append(u)
            for v in child[u]:
                q.append(v)
        layers.append(cur_layer)

    max_num = -1
    res_layer = []
    for lay in layers:
        if len(lay) > max_num:
            max_num = len(lay)
            res_layer = lay

    print(f"{max_num} [{' '.join(map(str, res_layer))}]")

if __name__ == "__main__":
    main()
