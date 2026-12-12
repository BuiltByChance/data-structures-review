"""与标准库及手算结果对照。执行 python -m unittest discover -s lab -v。"""

from collections import deque
from random import Random
import unittest

from structures import (
    GRAPH, LinearMap, RingQueue, bfs, build_heap, dfs, path_to, pop_min, push_min,
)


class StructureTests(unittest.TestCase):
    def test_queue_wraparound(self):
        for cap in (1, 2, 3, 7):
            rng = Random(42)
            q = RingQueue(cap)
            ref = deque()
            for i in range(500):
                if rng.randrange(2):
                    if len(ref) == cap:
                        with self.assertRaises(OverflowError):
                            q.enqueue(i)
                    else:
                        value = None if i % 5 == 0 else i
                        q.enqueue(value)
                        ref.append(value)
                elif ref:
                    self.assertEqual(q.dequeue(), ref.popleft())
                else:
                    with self.assertRaises(IndexError):
                        q.dequeue()
                self.assertEqual(q.items(), list(ref))

    def test_map_tombstone_and_update(self):
        m = LinearMap(7)
        for k, v in zip((10, 17, 24, 4), "ABCD"):
            m.put(k, v)
        self.assertTrue(m.remove(17))
        self.assertEqual(m.get(24), (True, "C"))
        m.put(24, "E")
        self.assertEqual(m.size, 3)
        m.put(31, "F")
        self.assertEqual(m.snapshot()[4], (31, "F"))
        self.assertFalse(m.remove(17))
        self.assertEqual(m.get(24), (True, "E"))
        self.assertEqual(m.get(4), (True, "D"))

    def test_map_no_empty_slot(self):
        m = LinearMap(3)
        for k in (2, 5, 8):
            m.put(k, k)
        with self.assertRaises(OverflowError):
            m.put(11, 1)
        m.put(2, None)
        self.assertEqual(m.get(2), (True, None))
        for k in (2, 5, 8):
            self.assertTrue(m.remove(k))
        self.assertEqual(m.get(2), (False, None))
        m.put(-1, "A")
        self.assertEqual(m.get(-1), (True, "A"))

    def test_map_against_dict(self):
        rng = Random(987)
        m, ref = LinearMap(13), {}
        for i in range(1000):
            k = rng.randrange(-6, 7)
            if rng.randrange(2):
                m.put(k, i)
                ref[k] = i
            else:
                self.assertEqual(m.remove(k), k in ref)
                ref.pop(k, None)
            self.assertEqual(m.size, len(ref))
            for key in range(-6, 7):
                self.assertEqual(m.get(key), (key in ref, ref.get(key)))

    def test_heap_order(self):
        rng = Random(7)
        for n in range(50):
            a = [rng.randrange(-10, 11) for _ in range(n)]
            expected = sorted(a + [1, -3, 1])
            build_heap(a)
            self.assertTrue(all(a[(i-1)//2] <= a[i] for i in range(1, n)))
            for k in (1, -3, 1):
                push_min(a, k)
            self.assertEqual([pop_min(a) for _ in expected], expected)
            with self.assertRaises(IndexError):
                pop_min(a)

    def test_traversals(self):
        dist, parent = bfs(GRAPH, "A")
        self.assertEqual(list(dist), list("ABCDEF"))
        self.assertEqual(dist, dict(A=0, B=1, C=1, D=2, E=2, F=3))
        self.assertEqual(path_to(parent, "F"), list("ABDF"))
        self.assertEqual(path_to(parent, "A"), ["A"])
        self.assertEqual(path_to(parent, "G"), [])
        self.assertEqual(dfs(GRAPH, "A"), list("ABDFEC"))
        self.assertEqual(dfs(GRAPH, "G"), ["G"])
        other, pred = bfs({**GRAPH, "A": ("C", "B")}, "A")
        self.assertEqual(other, dist)
        self.assertEqual(pred["E"], "C")


if __name__ == "__main__":
    unittest.main()
