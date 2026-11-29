"""
某Team组织团建活动，团队成员的年龄如下：25, 26, 30, 35, 28, 33, 35, 40, 27, 43

- 组织者要求在某项趣味活动中，按年龄把这些人员以 30-35 岁为界，从左至右分成 3 堆：
  - 即 30 岁以下、30-35 岁、35 岁以上（注：每堆内部不要求排序）
- 输入：[25, 26, 30, 35, 28, 33, 35, 40, 27, 43]
- 输出：[25, 26, 27, 30, 33, 35, 35, 40, 43] / …（注：输出结果不唯一，能满足要求即可）
- 要求：时间复杂度 O(N)，空间复杂度 O(1)
"""

# 我的题解：双指针
def fun(nums, mid):
    n = len(nums)
    if n == 0 or n == 1:
        return nums

    left, right = 0, n-1
    while left <= right:
        while left <= right and nums[left] <= mid:
            left += 1
        while left <= right and nums[right] > mid:
            right -= 1
        if left <= right:
            nums[left], nums[right] = nums[right], nums[left]
            left += 1
            right -= 1
        print("while内:",nums)
    return nums

nums = [25, 26, 30, 35, 28, 33, 35, 40, 27, 43]
num_right = 35
num_left = 30 - 1

nums = fun(nums, num_right)
print(nums)

end = 0
while nums[end] <= num_right:
    end += 1

nums[:end] = fun(nums[:end], num_left)
print(nums)

# 豆包题解：三指针
def partition_age(nums):
    low = mid = 0
    high = len(nums) - 1
    while mid <= high:
        if nums[mid] < 30:
            nums[low], nums[mid] = nums[mid], nums[low]
            low += 1
            mid += 1
        elif 30 <= nums[mid] <= 35:
            mid += 1
        else: # >35
            nums[mid], nums[high] = nums[high], nums[mid]
            high -= 1
    return nums

arr = [25, 26, 30, 35, 28, 33, 35, 40, 27, 43]
print(partition_age(arr))
