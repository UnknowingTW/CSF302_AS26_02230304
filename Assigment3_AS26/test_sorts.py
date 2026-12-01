"""Part B - tests for sorts.py.  Run with:  python -m pytest -v test_sorts.py"""

import random
import sys

import pytest

from sorts import quicksort_basic, quicksort_improved, insertion_sort

SORTS = {
    "basic": quicksort_basic,
    "improved": quicksort_improved,
    "improved_cutoff1": lambda a: quicksort_improved(a, cutoff=1),
    "improved_cutoff64": lambda a: quicksort_improved(a, cutoff=64),
}


def check(sort_fn, data):
    a = list(data)
    expected = sorted(data)          # sorted() is used only to check answers
    result = sort_fn(a)
    assert result is None, "sort must work in place and return None"
    assert a == expected


# ---- 500+ random lists ------------------------------------------------------

@pytest.mark.parametrize("name", SORTS)
def test_500_random_lists(name):
    rng = random.Random(302)
    for _ in range(600):
        n = rng.randint(0, 200)
        lo = rng.randint(-1000, 0)
        hi = rng.randint(0, 1000)
        data = [rng.randint(lo, hi) for _ in range(n)]
        check(SORTS[name], data)


# ---- special cases ----------------------------------------------------------

SMALL_CASES = {
    "empty": [],
    "one_element": [42],
    "two_elements": [2, 1],
    "all_equal": [7] * 50,
    "already_sorted": list(range(100)),
    "reverse_sorted": list(range(100, 0, -1)),
    "negative_numbers": [-5, 3, -1, 0, -100, 99, -5, 2],
    "all_negative": [-3, -9, -1, -7],
    "few_distinct": [100, 500, 100, 500, 500, 100] * 10,
}


@pytest.mark.parametrize("name", SORTS)
@pytest.mark.parametrize("case", SMALL_CASES)
def test_special_cases(name, case):
    check(SORTS[name], SMALL_CASES[case])


# ---- the improved sort must survive the inputs that break the basic one -----

@pytest.mark.parametrize("data", [
    list(range(100_000)),                                  # sorted
    list(range(100_000, 0, -1)),                           # reverse sorted
    [random.Random(1).randint(0, 9) for _ in range(100_000)],  # duplicates
    [500] * 100_000,                                       # all equal
], ids=["sorted", "reverse", "dups0-9", "all_equal"])
def test_improved_large_adversarial(data):
    check(quicksort_improved, data)


def test_basic_crashes_on_large_sorted_input():
    """Documents the bug: depth ~n exceeds Python's recursion limit."""
    n = sys.getrecursionlimit() + 100
    with pytest.raises(RecursionError):
        quicksort_basic(list(range(n)))


def test_improved_recursion_depth_is_logarithmic(monkeypatch):
    import sorts
    depth = {"cur": 0, "max": 0}
    original = sorts._quicksort_improved

    def traced(*args):
        depth["cur"] += 1
        depth["max"] = max(depth["max"], depth["cur"])
        try:
            return original(*args)
        finally:
            depth["cur"] -= 1

    monkeypatch.setattr(sorts, "_quicksort_improved", traced)
    n = 1 << 16
    sorts.quicksort_improved(list(range(n)), cutoff=1)
    assert depth["max"] <= 16 + 1      # log2(65536) = 16


def test_insertion_sort_subrange():
    a = [9, 5, 4, 3, 2, 1, 0]
    insertion_sort(a, 1, 4)
    assert a == [9, 2, 3, 4, 5, 1, 0]


def test_invalid_cutoff():
    with pytest.raises(ValueError):
        quicksort_improved([3, 1, 2], cutoff=0)
