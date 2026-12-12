"""用第 03、04、07 章的输入检查容器状态。运行 python lab/structures.py。"""

from collections import deque


class RingQueue:
    """固定容量循环队列。h 指向队头，n 为元素数，全部槽位可用。"""

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("容量必须为正")
        self.a = [None] * capacity
        self.h = self.n = 0

    def enqueue(self, value):
        if self.n == len(self.a):
            raise OverflowError("队列已满")
        self.a[(self.h + self.n) % len(self.a)] = value
        self.n += 1

    def dequeue(self):
        if not self.n:
            raise IndexError("队列为空")
        value = self.a[self.h]
        self.a[self.h] = None  # 释放对出队对象的引用，判空仍依据 n
        self.h = (self.h + 1) % len(self.a)
        self.n -= 1
        return value

    def items(self):
        return [self.a[(self.h + i) % len(self.a)] for i in range(self.n)]


_EMPTY = object()
_DELETED = object()


class LinearMap:
    """整数键、固定容量、线性探测。与第 04 章一样用 key % m 确定起点。"""

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("容量必须为正")
        self.slots = [_EMPTY] * capacity
        self.size = 0

    def _locate(self, key):
        m = len(self.slots)
        first_deleted = None
        for offset in range(m):
            i = (key + offset) % m
            entry = self.slots[i]
            if entry is _EMPTY:
                return False, i if first_deleted is None else first_deleted
            if entry is _DELETED:
                if first_deleted is None:
                    first_deleted = i
            elif entry[0] == key:
                return True, i
        return False, first_deleted

    def put(self, key, value):
        found, i = self._locate(key)
        if i is None:
            raise OverflowError("没有可写入的槽位")
        self.slots[i] = (key, value)
        if not found:
            self.size += 1

    def get(self, key):
        found, i = self._locate(key)
        return (True, self.slots[i][1]) if found else (False, None)

    def remove(self, key):
        found, i = self._locate(key)
        if found:
            self.slots[i] = _DELETED
            self.size -= 1
        return found

    def snapshot(self):
        return ["空" if e is _EMPTY else "已删" if e is _DELETED else e
                for e in self.slots]


def sift_down(a, i):
    n = len(a)
    while 2 * i + 1 < n:
        child = 2 * i + 1
        if child + 1 < n and a[child + 1] < a[child]:
            child += 1
        if a[i] <= a[child]:
            break
        a[i], a[child] = a[child], a[i]
        i = child


def build_heap(a):
    for i in range(len(a) // 2 - 1, -1, -1):
        sift_down(a, i)


def push_min(a, key):
    a.append(key)
    i = len(a) - 1
    while i > 0:
        parent = (i - 1) // 2
        if a[parent] <= a[i]:
            break
        a[parent], a[i] = a[i], a[parent]
        i = parent


def pop_min(a):
    if not a:
        raise IndexError("堆为空")
    result = a[0]
    tail = a.pop()
    if a:
        a[0] = tail
        sift_down(a, 0)
    return result


GRAPH = {
    "A": ("B", "C"), "B": ("D", "E"), "C": ("E",),
    "D": ("F",), "E": ("A", "F"), "F": (), "G": (),
}


def bfs(graph, start):
    """对邻接表做 BFS。距离字典的插入顺序就是发现次序。"""
    dist, parent = {start: 0}, {start: None}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)
    return dist, parent


def path_to(parent, end):
    """从 BFS 前驱表还原路径。这里的顶点为字符串，None 表示无前驱。"""
    if end not in parent:
        return []
    path = []
    while end is not None:
        path.append(end)
        end = parent[end]
    return path[::-1]


def dfs(graph, start):
    seen, order = set(), []

    def visit(u):
        seen.add(u)
        order.append(u)
        for v in graph[u]:
            if v not in seen:
                visit(v)

    visit(start)
    return order


def demo():
    q = RingQueue(4)
    for value in "ABC":
        q.enqueue(value)
    q.dequeue()
    q.dequeue()
    for value in "DEF":
        q.enqueue(value)
    print("03 循环队列的物理顺序", q.a, "出队顺序", q.items())

    table = LinearMap(7)
    for key, value in zip((10, 17, 24, 4), "ABCD"):
        table.put(key, value)
    table.remove(17)
    print("04 删除 17 后", table.snapshot(), "查 24", table.get(24))
    table.put(24, "E")
    table.put(31, "F")
    print("   更新 24 并插入 31 后", table.snapshot(), "键数", table.size)

    a = [2, 4, 3, 9, 7, 8, 5]
    push_min(a, 1)
    print("07 插入 1", a)
    print("   弹出", pop_min(a), "剩余", a)
    dist, parent = bfs(GRAPH, "A")
    print("   BFS 距离", dist, "到 F 的路径", path_to(parent, "F"))
    print("   DFS 次序", dfs(GRAPH, "A"))


if __name__ == "__main__":
    demo()
