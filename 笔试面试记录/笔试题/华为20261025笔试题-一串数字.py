"""
给你一个数组，有正数有负数，没有0。
负数向左移动，正数向右移动。如果遇到相撞，则比对绝对值，大的数继续移动，小的数被移除，相等则两者都被移除。
数字移出边界则被保留到最终结果，求最终结果。

示例：
输入：5 10 -5
输出：[5 10]
"""

def asteroidCollision(asteroids):
    stack = []
    for a in asteroids:
        alive = True
        while alive and a < 0 and stack and stack[-1] > 0:
            top = stack[-1]
            if top < -a:
                stack.pop()
            elif top == -a:
                stack.pop()
                alive = False
            else:
                alive = False
        if alive:
            stack.append(a)
    return stack

def main():
    import sys
    data = list(map(int, sys.stdin.readline().split()))
    res = asteroidCollision(data)
    # 输出格式 [a b c]
    print(f"[{' '.join(map(str, res))}]")   # 注意输出拼接方式

if __name__ == "__main__":
    main()

