"""
给你一个满足下述两条属性的 m x n 整数矩阵：

每行中的整数从左到右按非严格递增顺序排列。
每行的第一个整数大于前一行的最后一个整数。
给你一个整数 target ，如果 target 在矩阵中，返回 true ；否则，返回 false 。

你必须编写一个时间复杂度为 O(log(m * n)) 的解决方案。

 

示例 1：


输入：matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]], target = 3
输出：true
示例 2：


输入：matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]], target = 13
输出：false
 

提示：

m == matrix.length
n == matrix[i].length
1 <= m, n <= 100
-104 <= matrix[i][j], target <= 104
"""

# 我的题解：一次二分查找
class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:

        m, n = len(matrix), len(matrix[0])

        left, right = 0, m*n-1 
        while left <= right:
            mid = left + (right - left) // 2 
            if matrix[mid//n][mid%n] < target:
                left = mid + 1
            elif matrix[mid//n][mid%n] > target:
                right = mid - 1
            else:
                return True 
        return False 
        
