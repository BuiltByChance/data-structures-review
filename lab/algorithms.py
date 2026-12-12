"""第 08、09 章的可运行练习。输入均采用列表。

冒泡、选择、插入、归并和快排直接修改原列表。
计数、桶和基数排序返回新列表。先预测结果，再运行 python lab/algorithms.py。
"""

from random import Random, randrange


# 08 · 五种比较排序
def bubble_sort(a):
    for end in range(len(a) - 1, 0, -1):
        changed = False
        for j in range(end):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                changed = True
        if not changed:
            break


def selection_sort(a):
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]


def insertion_sort(a):
    for i in range(1, len(a)):
        x, j = a[i], i
        while j > 0 and a[j - 1] > x:
            a[j] = a[j - 1]
            j -= 1
        a[j] = x


def merge_sort(a):
    buf = [None] * len(a)

    def sort(lo, hi):
        if hi - lo < 2:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid, hi)
        i, j = lo, mid
        for w in range(lo, hi):
            if j == hi or (i < mid and a[i] <= a[j]):
                buf[w] = a[i]
                i += 1
            else:
                buf[w] = a[j]
                j += 1
        for w in range(lo, hi):
            a[w] = buf[w]

    sort(0, len(a))


def quick_sort(a):
    def sort(lo, hi):
        while hi - lo > 1:
            p = a[randrange(lo, hi)]
            lt, i, gt = lo, lo, hi
            while i < gt:
                if a[i] < p:
                    a[lt], a[i] = a[i], a[lt]
                    lt += 1
                    i += 1
                elif a[i] > p:
                    gt -= 1
                    a[i], a[gt] = a[gt], a[i]
                else:
                    i += 1
            if lt - lo < hi - gt:
                sort(lo, lt)
                lo = gt
            else:
                sort(gt, hi)
                hi = lt

    sort(0, len(a))


# 08 · 用整数值域、桶和数位排序
def counting_sort(a, key=lambda x: x):
    if not a:
        return []
    low, high = min(map(key, a)), max(map(key, a))
    end = [0] * (high - low + 1)
    for x in a:
        end[key(x) - low] += 1
    for i in range(1, len(end)):
        end[i] += end[i - 1]
    out = [None] * len(a)
    for x in reversed(a):
        j = key(x) - low
        end[j] -= 1
        out[end[j]] = x
    return out


def bucket_sort(a, b):
    if b < 1:
        raise ValueError("桶数必须为正整数")
    buckets = [[] for _ in range(b)]
    for x in a:
        if not 0 <= x < 1:
            raise ValueError("需要 [0, 1) 内的数")
        buckets[int(x * b)].append(x)
    out = []
    for group in buckets:
        insertion_sort(group)
        out.extend(group)
    return out


def radix_sort(a):
    if any(x < 0 for x in a):
        raise ValueError("此版本只处理非负整数")
    out = list(a)
    high = max(out, default=0)
    place = 1
    while place <= high:
        out = counting_sort(out, key=lambda x: (x // place) % 10)
        place *= 10
    return out


# 09 · 顺序查找接受无序列表，其余三种查找要求升序排列
def linear_search(a, x):
    for i, value in enumerate(a):
        if value == x:
            return i
    return -1


def lower_bound(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def upper_bound(a, x):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def interpolation_search(a, x):
    lo, hi = 0, len(a)
    while lo < hi and a[lo] <= x <= a[hi - 1]:
        left, right = a[lo], a[hi - 1]
        if left == right:
            return lo
        pos = lo + (x - left) * (hi - 1 - lo) // (right - left)
        if a[pos] == x:
            return pos
        if a[pos] < x:
            lo = pos + 1
        else:
            hi = pos
    return -1


# 09 · 洗牌、最少硬币与组合枚举
def shuffle_in_place(a, rng):
    for i in range(len(a) - 1, 0, -1):
        j = rng.randrange(i + 1)
        a[i], a[j] = a[j], a[i]


def min_coins(coins, target):
    # 前提：target 为非负整数，coins 是正整数面额列表
    inf = float("inf")
    dp = [0] + [inf] * target
    for s in range(1, target + 1):
        for c in coins:
            if c <= s:
                dp[s] = min(dp[s], dp[s - c] + 1)
    return -1 if dp[target] == inf else dp[target]


def combinations(coins, target):
    # 同样假定面额均为正整数，target 为非负整数
    values = sorted(set(coins))
    path, out = [], []

    def visit(start, remain):
        if remain == 0:
            out.append(path.copy())
            return
        for i in range(start, len(values)):
            c = values[i]
            if c > remain:
                break
            path.append(c)
            visit(i, remain - c)
            path.pop()

    visit(0, target)
    return out


def demo():
    scores = [4, 2, 4, 1, 3]
    print("原始分数", scores)
    for sort in (bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort):
        a = scores.copy()
        sort(a)
        print(f"{sort.__name__:16}", a)

    papers = [(4, "甲"), (2, ""), (4, "乙"), (1, ""), (3, "")]
    print("稳定计数排序", counting_sort(papers, key=lambda row: row[0]))
    print("四个等宽桶", bucket_sort([0.62, 0.18, 0.56, 0.91, 0.21], 4))
    print("十进制基数排序", radix_sort([21, 13, 12, 3, 11]))

    a = [1, 3, 3, 3, 7, 9]
    print("待查列表", a)
    for x in (3, 5):
        lo, hi = lower_bound(a, x), upper_bound(a, x)
        print(f"查 {x}，顺序查找返回 {linear_search(a, x)}，"
              f"命中区间 [{lo}, {hi})，出现 {hi - lo} 次")
    print("在 [10, 20, 30, 40, 50, 60] 内插查找 50 的下标",
          interpolation_search([10, 20, 30, 40, 50, 60], 50))

    cards = ["A", "B", "C"]
    shuffle_in_place(cards, Random(42))
    print("洗牌结果（种子 42）", cards)
    coins = [1, 3, 4]
    print("用 1、3、4 凑 6，最少枚数", min_coins(coins, 6))
    print("不同组合", combinations(coins, 6))


if __name__ == "__main__":
    demo()
