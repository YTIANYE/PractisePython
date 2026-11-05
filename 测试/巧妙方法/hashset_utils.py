"""哈希表与集合技巧：去重、计数、异位词判定。"""

from collections import Counter
from typing import List


def single_number(nums: List[int]) -> List[int]:
    """哈希表方法：使用 Counter 快速创建哈希表，返回只出现一次的元素。"""
    hashmap = Counter(nums)
    print(hashmap)  # Counter({1: 2, 0: 1, 2: 1})  # 默认出现次数多的会放在前面；若传入字符串，则统计字符串中字母出现次数
    result = []
    for k in hashmap.keys():
        if hashmap[k] == 1:
            result.append(k)
    return result


def all_unique(lst) -> bool:
    """重复元素判定：使用 set() 移除所有重复元素。"""
    return len(lst) == len(set(lst))


def anagram(first: str, second: str) -> bool:
    """字符元素组成判定：检查两个字符串的组成元素是不是一样的（异位词）。"""
    return Counter(first) == Counter(second)


if __name__ == "__main__":
    print(single_number([2, 2, 3, 2]))
    print("all_unique([1, 2, 3]):", all_unique([1, 2, 3]))
    print("all_unique([1, 2, 2]):", all_unique([1, 2, 2]))
    print("anagram('abc', 'cba'):", anagram("abc", "cba"))
