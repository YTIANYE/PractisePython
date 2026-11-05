"""字符串处理技巧。"""


def is_palindrome() -> bool:
    """（for .. in .. if）形式的用法 —— 快速判断回文串。"""
    s = "A man, a plan, a canal: Panama"
    # isalnum() 如果字符串至少有一个字符并且所有字符都是字母或数字则返回 True，否则返回 False
    sgood_rev = "".join(ch.lower() for ch in s if ch.isalnum())  # "xxx".join 同时完成「是否数字或字母」判断和小写化，很棒
    return sgood_rev == sgood_rev[::-1]  # 这个正反比对太简洁了


def print_n_string() -> None:
    """打印 N 次字符串。"""
    n = 2
    s = "Programming"
    print(s * n)


def join_demo() -> None:
    """逗号连接 .join() 用法。"""
    hobbies = ["basketball", "football", "swimming"]
    print("My hobbies are: " + ", ".join(hobbies))


if __name__ == "__main__":
    print("is_palindrome:", is_palindrome())
    print_n_string()
    join_demo()
