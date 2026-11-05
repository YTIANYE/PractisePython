"""列表操作技巧：初始化、展开、频率。"""


def dict_in_list() -> None:
    """两种不同的方式，在 list 中初始化多个字典。"""
    rows = [{}] * 9      # 这里的 * 9 是把 {} 这个对象复制了 9 次，更改值的时候，每个被复制的对象也会跟随更改
    columns = [{} for i in range(9)]  # [{}, {}, {}, {}, {}, {}, {}, {}, {}]
    print(rows)
    print(columns)
    # 造成这样的结果是因为两者的初始化不一样，我的天呀，原来是这样。
    rows[0][0] = 1  # 每一个字典都加入了，例如 [{0: 1}, {0: 1}, ...]
    columns[0][0] = 1  # 只是一个字典中加入了
    print(rows)     # [{0: 1}, {0: 1}, {0: 1}, ...]
    print(columns)  # [{0: 1}, {}, {}, {}, {}, {}, {}, {}, {}]


def spread(arg):
    """展开一层：把列表中的子列表元素抽出来，非列表元素直接保留。"""
    ret = []
    for i in arg:
        if isinstance(i, list):
            ret.extend(i)
        else:
            ret.append(i)
    return ret


def deep_flatten(lst):
    """通过递归的方式将列表的嵌套展开为单个列表。"""
    result = []
    result.extend(
        spread(list(map(lambda x: deep_flatten(x) if type(x) == list else x, lst))))
    return result


def frequent_demo() -> None:
    """元素频率：根据元素频率取列表中最常见的元素。"""
    def most_frequent(l):
        return max(set(l), key=l.count)
    l = [1, 2, 1, 2, 3, 2, 1, 4, 2]
    print(most_frequent(l))


if __name__ == "__main__":
    dict_in_list()
    print("spread:", spread([1, 2, 3, [4, 5, 6], [7], 8, 9]))  # [1,2,3,4,5,6,7,8,9]
    print("deep_flatten:", deep_flatten([1, [2], [[3], 4], 5]))  # [1,2,3,4,5]
    frequent_demo()
