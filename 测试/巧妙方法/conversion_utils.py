"""进制转换与无穷大表示。"""


def binary_to_decimal() -> None:
    """二进制字符串转十进制数字。"""
    s = "1010"
    num = int(s, 2)
    print(num)  # 10


def decimal_to_binary() -> None:
    """十进制数字转二进制字符串。"""
    num = 10
    s = bin(num)[2:]  # 去掉前缀 '0b'
    print(s)  # "1010"


def infinity_demo() -> None:
    """无穷大表示，常与最小窗口长度等初始化配合使用。"""
    import math
    min_len = float("inf")  # 记录最小窗口长度，初始为无穷大
    print(min_len)
    print(math.inf)  # 输出: inf


if __name__ == "__main__":
    binary_to_decimal()
    decimal_to_binary()
    infinity_demo()
