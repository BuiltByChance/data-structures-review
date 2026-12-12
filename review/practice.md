# 实现与调试 · 从能运行到能解释

[复习首页](../README.md) · [课号索引](course-map.md) · [综合自测](exam.md)

建议每次只选一项实验。先在纸上写出两次操作之间的变化，再运行程序。若预测错了，找到第一个出现差异的步骤，写下当时本应成立的条件。

## 在本地运行

从仓库根目录打开终端。使用 Python 3.10 或以上版本，只需标准库。若系统的命令名为 `python3` 或 `py`，相应替换 `python`。

```sh
python lab/structures.py
python lab/algorithms.py
python -m unittest discover -s lab -v
```

| 想验证什么 | 阅读实现 | 阅读测试 |
|---|---|---|
| 队列回绕、删除冲突键、堆上下调整、图的遍历 | [structures.py](../lab/structures.py) | [test_structures.py](../lab/test_structures.py) |
| 八种排序、四种查找函数、洗牌、最少硬币和组合枚举 | [algorithms.py](../lab/algorithms.py) | [test_algorithms.py](../lab/test_algorithms.py) |

练习代码优先展示状态变化。队列和哈希表使用固定容量，满时抛出异常。排序中前五种修改列表，计数、桶、基数返回新列表。先看返回值和副作用，再写断言。第 02 章另含 C 插入示例，第 05 章有一组 C 接口声明。

## 三次短练习

### 第一次 · 盯住一个发生变化的下标

**任务**　重现 [03](../notes/03-stacks-queues.md) 的容量 4 队列。给 `RingQueue.enqueue` 的数组写入行设断点，观察 `self.h`、`self.n`、`len(self.a)`、`(self.h + self.n) % len(self.a)`。

1. 入 A、B、C，出两项，再入 D、E、F。哪一次写入从末尾回到了下标 0？
2. 入 F 后检查 `items()` 与底层数组。两者顺序不同，哪一个决定谁先出队？
3. 在自己的练习副本中把写入位置改为 `self.n`，再次运行测试。找出能让错误出现的最短操作序列之一。

<details>
<summary>对照结果</summary>

E 写进下标 0。底层数组是 `[E,F,C,D]`，出队顺序为 `[C,D,E,F]`。容量 2 时，入 A、出 A、入 B 就可以发现错误。此时队头在下标 1，错误版本却把 B 写进了 0。也可以把这三步单独写成回归测试。

</details>

### 第二次 · 追踪一条不能中断的路径

**任务**　重现 [04](../notes/04-hashing.md) 的冲突。观察 `LinearMap._locate` 的 `i`、`entry` 和 `first_deleted`，按时间写下每个槽位。

```text
容量 7
插入 10、17、24 → 删除 17 → 更新 24 → 插入 31
```

插入与查找共用同一个定位函数。为什么需要同时返回“是否命中”和“槽位下标”？再测试值为 `None` 的键，怎样区分“找到但值为空”和“没有此键”？

<details>
<summary>对照结果</summary>

更新 24 时依次看 3、4、5。下标 4 只作为备选，直到找到下标 5 的原键才能确认是覆盖。插入 31 时依次看 3、4、5、6，确认不存在后写 4。下标能表示旧键位置，也能表示空位，命中标记区分两者。`get` 分别返回 `(True, None)` 和 `(False, None)`。

</details>

### 第三次 · 让简单解法检验复杂解法

**任务**　把 [09](../notes/09-search-design.md) 的两次二分与一次线性计数对照。下面的代码可在仓库根目录用 Python 交互环境运行。

```python
from itertools import combinations_with_replacement
from lab.algorithms import lower_bound, upper_bound

for n in range(7):
    for row in combinations_with_replacement(range(4), n):
        a = list(row)
        for x in range(-1, 5):
            lo = lower_bound(a, x)
            hi = upper_bound(a, x)
            assert 0 <= lo <= hi <= n
            assert hi - lo == a.count(x)
            assert all(v < x for v in a[:lo])
            assert all(v > x for v in a[hi:])
print("通过")
```

再给 [07](../notes/07-heap-graph.md) 的图改变一次邻居顺序。对比 BFS 的访问序列、距离和前驱，找出应当保持不变的量。这类测试适用于有多个正确答案的题，直接比较某个固定输出会把别的正确解误判为错误。

## 从 C 到 Java，保持同一份接口约定

旧版实现中出现了 C 与 Java。可以用同一组操作检验两个版本，逐个比较行为。下面以自己实现学生名单为例。

| 要明确的问题 | C 的一种写法 | Java 的一种写法 |
|---|---|---|
| 谁维护长度与容量？ | `struct` 内保存数据指针、长度、容量 | 类的私有字段保存数组引用和逻辑长度，容量由数组长度给出 |
| 追加与越界如何区分？ | `insert(v, i, value)` 接受 `i == n`，读取只接受 `i < n`，负索引需在转换为无符号前处理 | `add(i, value)` 允许末尾位置，`get(i)` 要求 `0 ≤ i < size`，越界抛异常 |
| 记录怎样存？ | [第 02 章](../notes/02-linear.md)按值复制定长记录。若另存指针，明确谁释放 | `Student[]` 存对象引用。复制引用后，两处可能指向同一可变对象 |
| 删除后做什么？ | 更新链接和长度，按所有权释放，避免继续使用失效地址 | 清掉数组中失效的末尾引用，避免已删除元素仍被容器持有 |
| 如何隐藏细节？ | [第 05 章](../notes/05-trees.md)的不透明指针、头文件与私有辅助函数 | 对外给出接口，将节点类和更新方法设为私有 |

**共同测试**　空表首次插入 → 在开头插入 → 在末尾插入 → 尝试越界 → 触发扩容 → 删除唯一剩余项 → 再次插入。对照长度、元素顺序、失败后状态，避免把不同语言的内存布局当作测试结果。

## 调试记录卡

用能表达约定的名称。`head` 是头节点还是逻辑下标？`end` 是最后一个有效元素还是下一个空位？选定后把条件写在接口旁。遇到循环错误，优先检查每轮规模是否严格缩小。

| 项目 | 一条示例记录 |
|---|---|
| 原问题 | 在升序数组中找第一个大于等于 x 的位置 |
| 最小失败输入 | `a = [3]`，`x = 4` |
| 预计 / 实际 | 应返回 1，程序重复检查下标 0 |
| 最早出错的状态 | `lo = 0, hi = 1, mid = 0`，执行 `lo = mid` 后区间未缩小 |
| 修复依据 | `a[mid] < x` 已排除 mid，所以应写 `lo = mid + 1` |
| 回归用例 | 空数组、全相等、目标在首尾、目标比所有值都大、目标不存在但落在中间 |

[复习首页](../README.md) · [速查表](quick-reference.md) · [综合自测](exam.md)
