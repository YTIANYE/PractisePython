"""
打印二叉树的左视图
"""

from collections import deque

class Node():
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def left_v(root):
    if root is None:
        return []
    res = []
	que = deque([root])    # 注意deque的使用方法
    while que:
        q = que                # q 拿到当前层 deque
        que = deque()          # que 指向全新空队列，用来收下一层
        res.append(q[0].val)
        while q:
            node = q.popleft()
            if node.left:
                que.append(node.left)
            if node.right:
                que.append(node.right)  # 修复点
    return res