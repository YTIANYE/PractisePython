"""函数技巧：链式调用、枚举遍历等。"""


def chained_call() -> None:
    """链式函数调用：在一行代码内根据条件选择调用多个函数之一。"""
    def add(a, b):
        return a + b

    def subtract(a, b):
        return a - b

    a, b = 4, 5
    print((subtract if a > b else add)(a, b))  # 9


def enumerate_demo() -> None:
    """使用枚举遍历：同时拿到索引和元素。"""
    l = ["a", "b", "c", "d"]
    for index, element in enumerate(l):
        print("Value", element, "Index ", index)
        # ('Value', 'a', 'Index ', 0)
        # ('Value', 'b', 'Index ', 1)
        # ('Value', 'c', 'Index ', 2)
        # ('Value', 'd', 'Index ', 3)


if __name__ == "__main__":
    chained_call()
    enumerate_demo()
