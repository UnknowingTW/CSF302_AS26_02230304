"""CSF302 Assignment 3 - Fixing a slow quicksort.

Both functions sort a list of integers *in place* into ascending order and
return None.  Neither uses sorted() or list.sort().
"""

import random

# ---------------------------------------------------------------------------
# Part A.1 - textbook quicksort
# ---------------------------------------------------------------------------

def _lomuto_partition(a, lo, hi):
    """Lomuto partition of a[lo..hi] using the last element as pivot.

    After the call, a[lo..p-1] <= pivot, a[p] == pivot, a[p+1..hi] > pivot.
    Returns the final pivot index p.
    """
    pivot = a[hi]
    i = lo - 1
    for j in range(lo, hi):
        if a[j] <= pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i + 1], a[hi] = a[hi], a[i + 1]
    return i + 1


def _quicksort_basic(a, lo, hi):
    if lo < hi:
        p = _lomuto_partition(a, lo, hi)
        _quicksort_basic(a, lo, p - 1)
        _quicksort_basic(a, p + 1, hi)


def quicksort_basic(a):
    """Textbook quicksort: Lomuto partition, last element as pivot.

    Worst case Theta(n^2) time and Theta(n) recursion depth, which happens on
    already-sorted input and on input with many equal keys.
    """
    _quicksort_basic(a, 0, len(a) - 1)


# ---------------------------------------------------------------------------
# Part A.2 - improved quicksort
# ---------------------------------------------------------------------------

def insertion_sort(a, lo, hi):
    """Sort a[lo..hi] (inclusive) in place by insertion sort."""
    for i in range(lo + 1, hi + 1):
        key = a[i]
        j = i - 1
        while j >= lo and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key


def _partition3(a, lo, hi, rng):
    """Three-way (Dijkstra) partition of a[lo..hi] around a random pivot.

    Afterwards a[lo..lt-1] < pivot, a[lt..gt] == pivot, a[gt+1..hi] > pivot.
    Returns (lt, gt).  Keys equal to the pivot are placed in their final
    position at once, so many duplicates make the sort *faster*, not slower.
    """
    k = rng.randint(lo, hi)
    pivot = a[k]
    lt, i, gt = lo, lo, hi
    while i <= gt:
        x = a[i]
        if x < pivot:
            a[lt], a[i] = x, a[lt]
            lt += 1
            i += 1
        elif x > pivot:
            a[gt], a[i] = x, a[gt]
            gt -= 1
        else:
            i += 1
    return lt, gt


def _quicksort_improved(a, lo, hi, cutoff, rng):
    # Loop on the larger part, recurse on the smaller one.  The smaller part
    # holds at most half the elements, so the recursion depth is <= log2(n).
    while hi - lo + 1 > cutoff:
        lt, gt = _partition3(a, lo, hi, rng)
        if lt - lo < hi - gt:
            _quicksort_improved(a, lo, lt - 1, cutoff, rng)
            lo = gt + 1
        else:
            _quicksort_improved(a, gt + 1, hi, cutoff, rng)
            hi = lt - 1
    insertion_sort(a, lo, hi)


def quicksort_improved(a, cutoff=16, seed=None):
    """Improved quicksort.

    * random pivot  -> expected O(n log n) on *every* input order;
    * three-way partition -> equal keys do not cause quadratic behaviour;
    * insertion sort for parts of size <= cutoff -> less overhead;
    * recurse on the smaller part, loop on the larger -> depth O(log n).

    `seed` is optional and only used to make experiments repeatable.
    """
    if cutoff < 1:
        raise ValueError("cutoff must be >= 1")
    rng = random.Random(seed)
    _quicksort_improved(a, 0, len(a) - 1, cutoff, rng)


# ---------------------------------------------------------------------------
# Ablation only (used in the report, not part of the required interface)
# ---------------------------------------------------------------------------

def _quicksort_random_lomuto(a, lo, hi, cutoff, rng):
    while hi - lo + 1 > cutoff:
        k = rng.randint(lo, hi)
        a[k], a[hi] = a[hi], a[k]
        p = _lomuto_partition(a, lo, hi)
        if p - lo < hi - p:
            _quicksort_random_lomuto(a, lo, p - 1, cutoff, rng)
            lo = p + 1
        else:
            _quicksort_random_lomuto(a, p + 1, hi, cutoff, rng)
            hi = p - 1
    insertion_sort(a, lo, hi)


def quicksort_random_lomuto(a, cutoff=16, seed=None):
    """Random pivot + cutoff + smaller-side recursion, but 2-way Lomuto.

    Used to show that a random pivot alone does NOT fix the duplicates case.
    """
    _quicksort_random_lomuto(a, 0, len(a) - 1, cutoff, random.Random(seed))
