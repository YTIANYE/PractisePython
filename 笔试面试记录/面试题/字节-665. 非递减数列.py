"""
给你一个长度为 n 的整数数组 nums ，请你判断在 最多 改变 1 个元素的情况下，该数组能否变成一个非递减数列。

我们是这样定义一个非递减数列的： 对于数组中任意的 i (0 <= i <= n-2)，总满足 nums[i] <= nums[i + 1]。

 

示例 1:

输入: nums = [4,2,3]
输出: true
解释: 你可以通过把第一个 4 变成 1 来使得它成为一个非递减数列。
示例 2:

输入: nums = [4,2,1]
输出: false
解释: 你不能在只改变一个元素的情况下将其变为非递减数列。
 

提示：

n == nums.length
1 <= n <= 104
-105 <= nums[i] <= 105
"""

# 官方题解：贪心
# 版本2：简写trick版本【可以AC，但省略了一部分赋值，理解成本高】
class Solution:
    def checkPossibility(self, nums: list[int]) -> bool:
        n = len(nums)
        cnt = 0  # 统计逆序次数，最多允许1次
        for i in range(1, n):
            # 找到一处逆序
            if nums[i-1] > nums[i]:
                cnt += 1
                if cnt > 1:
                    return False
                # 核心判断：存在i-2 并且 nums[i-2] > nums[i]
                # 此时必须抬高nums[i]，否则前面断层无法修复
                if i - 2 >= 0 and nums[i-2] > nums[i]:
                    nums[i] = nums[i-1]
                # 【重点trick】
                # 另一分支：i==1 或者 nums[i-2] <= nums[i]
                # 理论上应该执行 nums[i-1] = nums[i]
                # 但是下一轮循环只比较 nums[i] 和 nums[i+1]，nums[i-1]不再参与后续判断
                # 所以这个赋值可以省略，不影响后续校验结果
        return True



# 豆包题解
# 版本1：标准贪心写法【面试推荐，语义完整，显式修改数组】
class Solution:
    def checkPossibility(self, nums: list[int]) -> bool:
        modified = False  # 标记是否已经修改过一次
        for i in range(1, len(nums)):
            # 发现逆序：前一个 > 当前，违反非递减
            if nums[i] < nums[i-1]:
                if modified:
                    # 已经改过一次，又出现逆序，直接失败
                    return False
                # 贪心二选一修复
                # 情况1：i==1（没有i-2） 或者 nums[i-2] < nums[i]
                # 可以把前面那个大数压低：nums[i-1] = nums[i]
                if i == 1 or nums[i] >= nums[i-2]:
                    nums[i-1] = nums[i]
                else:
                    # 情况2：nums[i-2] > nums[i]，不能压低i-1
                    # 只能抬高当前nums[i]，和i-1保持一致
                    nums[i] = nums[i-1]
                modified = True
        return True





