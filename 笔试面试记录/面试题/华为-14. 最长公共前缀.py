"""
编写一个函数来查找字符串数组中的最长公共前缀。

如果不存在公共前缀，返回空字符串 ""。

 

示例 1：

输入：strs = ["flower","flow","flight"]
输出："fl"
示例 2：

输入：strs = ["dog","racecar","car"]
输出：""
解释：输入不存在公共前缀。
 

提示：

1 <= strs.length <= 200
0 <= strs[i].length <= 200
strs[i] 如果非空，则仅由小写英文字母组成
"""

# 我的题解：纵向遍历
class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        
        res = ""
        n = len(strs)
        if n == 1:
            return strs[0]

        minlen = float('inf')
        for i in range(n):
            minlen = min(len(strs[i]), minlen)
        
        for i in range(minlen):

            char = strs[0][i]
            for j in range(1, n):
                if char != strs[j][i]:
                    return res 
            res += char 

        return res 


        