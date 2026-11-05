"""
给定一个平衡括号字符串 S，按下述规则计算该字符串的分数：

() 得 1 分。
AB 得 A + B 分，其中 A 和 B 是平衡括号字符串。
(A) 得 2 * A 分，其中 A 是平衡括号字符串。
 

示例 1：

输入： "()"
输出： 1
示例 2：

输入： "(())"
输出： 2
示例 3：

输入： "()()"
输出： 2
示例 4：

输入： "(()(()))"
输出： 6
 

提示：

S 是平衡括号字符串，且只含有 ( 和 ) 。
2 <= S.length <= 50
"""

def fenshu(s: str):
    stack = [0]

    for char in s:
        if char == '(':
            stack.append(0)
            continue 
        # char == ')'
        
        fen = stack.pop()
        if fen == 0:
            fen = 1
        else:
            fen *= 2 
        stack[-1] += fen
    return stack[-1]

if __name__ == '__main__':
    print(fenshu("()"))
    print(fenshu("(())"))
    print(fenshu("()()"))
    print(fenshu("(()(()))"))


            



        




