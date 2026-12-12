"""在仓库根目录运行 python -m unittest discover -s lab -v。"""

import unittest
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from itertools import combinations_with_replacement, permutations, product
from random import Random
from unittest.mock import Mock, call, patch

from algorithms import (
    bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort,
    counting_sort, bucket_sort, radix_sort,
    linear_search, lower_bound, upper_bound, interpolation_search,
    shuffle_in_place, min_coins, combinations,
)


class SortingTests(unittest.TestCase):
    def test_comparison_sorts(self):
        # 穷举短数组，覆盖空表、逆序、重复值和负数。固定快排基准的随机序列。
        with patch("algorithms.randrange", Random(42).randrange):
            for sort in (bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort):
                for n in range(6):
                    for values in product((-1, 0, 1), repeat=n):
                        a = list(values)
                        sort(a)
                        self.assertEqual(a, sorted(values), (sort.__name__, values))

    def test_equal_scores_keep_submission_order(self):
        @dataclass(order=True)
        class Paper:
            score: int
            name: str = field(compare=False)

        papers = [Paper(4, "甲"), Paper(2, ""), Paper(4, "乙"), Paper(1, ""), Paper(3, "")]
        for sort in (bubble_sort, insertion_sort, merge_sort):
            a = papers.copy()
            sort(a)
            self.assertEqual([p.name for p in a[-2:]], ["甲", "乙"], sort.__name__)
        result = counting_sort(papers, key=lambda p: p.score)
        self.assertEqual([p.name for p in result[-2:]], ["甲", "乙"])
        # 选择排序的反例。只比较分数会漏掉甲乙换位。
        a = [Paper(2, "甲"), Paper(2, "乙"), Paper(1, "")]
        selection_sort(a)
        self.assertEqual([p.name for p in a], ["", "乙", "甲"])

    def test_counting_negative_keys(self):
        for a in ([], [-3], [-2, 4, -2, -3, 0]):
            before = a.copy()
            self.assertEqual(counting_sort(a), sorted(before))
            self.assertEqual(a, before)

    def test_bucket_endpoints_and_one_bucket(self):
        a = [0.99, 0.75, 0.5, 0.25, 0.25, 0.0]
        for b in (1, 4, 10):
            self.assertEqual(bucket_sort(a, b), sorted(a))
        self.assertEqual(bucket_sort([], 1), [])
        for values, b in (([1.0], 4), ([-0.1], 1), ([], 0)):
            with self.assertRaises(ValueError):
                bucket_sort(values, b)

    def test_radix_different_lengths(self):
        for a in ([], [0, 0], [21, 13, 12, 3, 11], [10000, 2, 102, 12, 2, 0]):
            self.assertEqual(radix_sort(a), sorted(a))
        with self.assertRaises(ValueError):
            radix_sort([-1, 2])


class SearchTests(unittest.TestCase):
    def test_linear_first_match_or_missing(self):
        self.assertEqual(linear_search([9, 3, 1, 3], 3), 1)
        self.assertEqual(linear_search([], 3), -1)
        self.assertEqual(linear_search([9, 1], 3), -1)

    def test_binary_boundaries_and_interpolation(self):
        for n in range(6):
            for values in combinations_with_replacement((-2, 0, 2, 10**9), n):
                a = list(values)
                for x in (-3, -2, 0, 1, 2, 10**9, 10**9 + 1):
                    lo, hi = bisect_left(a, x), bisect_right(a, x)
                    self.assertEqual((lower_bound(a, x), upper_bound(a, x)), (lo, hi), (a, x))
                    # 内插只承诺命中任意一个同值项。
                    hit = interpolation_search(a, x)
                    if lo == hi:
                        self.assertEqual(hit, -1, (a, x))
                    else:
                        self.assertIn(hit, range(lo, hi), (a, x))


class DesignTests(unittest.TestCase):
    def test_three_card_shuffle_all_six_paths(self):
        # 穷举两轮选择，直接核对六种排列各出现一次。
        results = []
        for choices in product(range(3), range(2)):
            rng = Mock()
            rng.randrange.side_effect = choices
            cards = list("ABC")
            shuffle_in_place(cards, rng)
            self.assertEqual(rng.randrange.call_args_list, [call(3), call(2)])
            results.append(tuple(cards))
        self.assertCountEqual(results, permutations("ABC"))

    def test_min_coins(self):
        self.assertEqual(min_coins([1, 3, 4], 6), 2)
        self.assertEqual(min_coins([2, 5], 3), -1)
        self.assertEqual(min_coins([2, 5], 0), 0)
        self.assertEqual(min_coins([2, 5], 10), 2)

    def test_combinations_ignore_order_and_duplicate_denominations(self):
        ways = combinations([4, 3, 1, 3], 6)
        self.assertCountEqual(ways, [[1] * 6, [1, 1, 1, 3], [1, 1, 4], [3, 3]])
        self.assertEqual(combinations([2, 5], 0), [[]])
        self.assertEqual(combinations([2, 5], 3), [])


if __name__ == "__main__":
    unittest.main()
