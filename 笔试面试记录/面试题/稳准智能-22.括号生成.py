"""
数字 n 代表生成括号的对数，请你设计一个函数，用于能够生成所有可能的并且 有效的 括号组合。

 

示例 1：

输入：n = 3
输出：["((()))","(()())","(())()","()(())","()()()"]
示例 2：

输入：n = 1
输出：["()"]
 

提示：

1 <= n <= 8
"""


def test2(n):

    res = []

    def dfs(n :int, s: str, left: int, right: int) :
        if left < n :
            dfs(n, s + '(', left + 1, right)
        if left > right and right < n:
            dfs(n, s + ')', left, right + 1)
        if left == n and right == n:
            temp_s = s[:]
            res.append(temp_s)
        return 

    dfs(n, "", 0, 0)
    return res 

print(test2(1))
print(test2(2))
print(test2(3)) # 输出：["((()))","(()())","(())()","()(())","()()()"]


"""
简洁版
def generateParenthesis(n):
    ans = []
    def backtrack(s, l, r):
        if len(s) == 2 * n:
            ans.append(s)
            return
        if l < n:
            backtrack(s+'(', l+1, r)
        if r < l:
            backtrack(s+')', l, r+1)
    backtrack("",0,0)
    return ans

"""

        
    
