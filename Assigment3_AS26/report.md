# Assignment 3: Fixing a Slow Quicksort

**Module:** CSF302, Unit 5 (Sorting)
**Files:** `sorts.py`, `test_sorts.py`, `experiments.py`, `make_figures.py`, `results.json`, `figures/`
**Setup:** Python 3.13, Linux, default recursion limit (1,000). All times are in milliseconds (ms) unless stated.

---

## 1. Summary

The bank's quicksort always picks the **last element** as the pivot. Real bank data is often **already sorted** and has **many repeated amounts**. With sorted data the pivot is always the largest value, so every split is as bad as it can be. The work grows like **n²** and the recursion goes **n levels deep**, so Python stops with `RecursionError`.

My improved version fixes this with four changes:

1. a **random pivot**, so the input order no longer matters;
2. a **three-way partition** (< pivot, = pivot, > pivot), so repeated amounts are handled quickly;
3. **insertion sort** for small parts (size ≤ cutoff);
4. **recurse on the smaller part and loop on the larger part**, so the depth is at most log₂ n.

Result: the improved sort never crashed, and on 64,000 items it takes about 0.1 seconds on every input type.

---

## 2. Part A: Implementation

**`quicksort_basic(a)`** uses the Lomuto partition with `a[hi]` as the pivot. Values `<= pivot` go to the left, then the pivot is put in its final place and both sides are sorted by recursion.

**`quicksort_improved(a, cutoff=16)`** works like this:

```python
def _quicksort_improved(a, lo, hi, cutoff, rng):
    while hi - lo + 1 > cutoff:
        lt, gt = _partition3(a, lo, hi, rng)      # random pivot, 3-way split
        if lt - lo < hi - gt:                     # left part is smaller
            _quicksort_improved(a, lo, lt - 1, cutoff, rng)
            lo = gt + 1                           # loop on the right part
        else:                                     # right part is smaller
            _quicksort_improved(a, gt + 1, hi, cutoff, rng)
            hi = lt - 1                           # loop on the left part
    insertion_sort(a, lo, hi)
```

- **Random pivot:** `rng.randint(lo, hi)` picks the pivot position.
- **Three-way partition:** after one pass, `a[lo..lt-1] < pivot`, `a[lt..gt] == pivot` and `a[gt+1..hi] > pivot`. All copies of the pivot are already in their final place and are never touched again.
- **Smaller-part recursion:** we only make a recursive call on the smaller part. The smaller part has at most half of the items, so each level of recursion at least halves the size. This means the depth is at most log₂ n (about 17 for n = 100,000).

**Why a random pivot alone is not enough.** The assignment asks for a random pivot. I first tried a random pivot with the normal two-way Lomuto partition (`quicksort_random_lomuto` in `sorts.py`). On the "many duplicates" data it was just as slow as the basic sort: **10.1 s** at n = 64,000 compared with **10.0 s** for the basic sort (with the recursion limit lifted). When all the values in a part are the same, Lomuto puts every value on the left side, whatever pivot you choose. So I added the three-way partition. This matches the bank's real problem of many Nu 100 and Nu 500 top-ups.

---

## 3. Part B: Testing

Run with `python -m pytest -v test_sorts.py`. **All 48 tests pass.**

| Test | What it checks |
|---|---|
| `test_500_random_lists` | 600 random lists (length 0–200, values from −1000 to 1000) compared with `sorted()`. Run for basic, improved, improved with cutoff 1 and improved with cutoff 64. |
| `test_special_cases` | Empty list, one element, two elements, all equal, already sorted, reverse sorted, negative numbers, all negative, few distinct values (100/500). Run for all four sort versions. |
| `test_improved_large_adversarial` | Improved sort on 100,000 items: sorted, reverse sorted, values 0–9, all equal. |
| `test_basic_crashes_on_large_sorted_input` | Shows the bug: basic sort raises `RecursionError` on sorted data. |
| `test_improved_recursion_depth_is_logarithmic` | Measures the real recursion depth on 65,536 sorted items: it is ≤ 17 = log₂ n + 1. |
| `test_insertion_sort_subrange`, `test_invalid_cutoff` | Insertion sort only touches `a[lo..hi]`; a cutoff below 1 is rejected. |

Every test also checks that the function returns `None`, which shows that it sorts **in place**.

---

## 4. Part C: Analysis

### 4.1 Timing on three input types

Each value is the best of 3 runs. "RecursionError" means the program crashed.

**Table 1. Random values (0 to 1,000,000), time in ms**

| n | basic | improved | sorted() |
|---:|---:|---:|---:|
| 1,000 | 0.8 | 0.9 | 0.06 |
| 2,000 | 1.8 | 1.9 | 0.16 |
| 4,000 | 3.8 | 4.2 | 0.37 |
| 8,000 | 8.6 | 9.3 | 0.81 |
| 16,000 | 13.1 | 19.7 | 1.74 |
| 32,000 | 29.6 | 44.3 | 3.85 |
| 64,000 | 67.7 | 94.6 | 8.86 |

**Table 2. Already sorted values, time in ms**

| n | basic | improved | sorted() |
|---:|---:|---:|---:|
| 1,000 | RecursionError | 0.9 | 0.006 |
| 2,000 | RecursionError | 2.0 | 0.011 |
| 4,000 | RecursionError | 4.5 | 0.022 |
| 8,000 | RecursionError | 9.2 | 0.049 |
| 16,000 | RecursionError | 19.5 | 0.093 |
| 32,000 | RecursionError | 41.8 | 0.22 |
| 64,000 | RecursionError | 95.1 | 0.65 |

**Table 3. Many duplicates (values 0 to 9), time in ms**

| n | basic | improved | sorted() |
|---:|---:|---:|---:|
| 1,000 | 2.7 | 0.27 | 0.04 |
| 2,000 | 10.3 | 0.46 | 0.10 |
| 4,000 | 40.1 | 0.74 | 0.22 |
| 8,000 | 157.8 | 1.6 | 0.47 |
| 16,000 | RecursionError | 4.1 | 0.94 |
| 32,000 | RecursionError | 6.3 | 1.94 |
| 64,000 | RecursionError | 12.1 | 3.84 |

![Figure 1](figures/fig1_timing.png)

**What the results show:**

- **Random data:** both sorts grow like n log n (about ×2.1 each time n doubles). The basic sort is a bit faster here (68 ms against 95 ms at 64,000). This is because the improved sort does extra work: it creates random numbers and makes two comparisons per item in the three-way partition. That is the cost of being safe on bad inputs.
- **Sorted data:** the basic sort crashes **even at n = 1,000**. The recursion depth is about n, and Python's limit is 1,000 frames. The improved sort takes the same time as on random data.
- **Duplicates:** the basic sort's time goes up about **×4 each time n doubles** (2.7 → 10.3 → 40.1 → 157.8 ms), which is n² growth. It crashes from n = 16,000. Each value (0 to 9) appears about n/10 times, and a block of equal values acts like sorted data, so the depth is about n/10. That is 800 at n = 8,000 (OK) and 1,600 at n = 16,000 (over the limit). The improved sort is actually *faster* on duplicates than on random data, because each pass removes a whole group of equal values.

**How slow would the basic sort be without the crash?** I ran it again in a thread with a large stack and a recursion limit of 1,000,000 (Figure 2).

**Table 4. Basic quicksort with the recursion limit lifted, time in seconds**

| n | sorted input | duplicates 0–9 |
|---:|---:|---:|
| 1,000 | 0.023 | 0.003 |
| 2,000 | 0.094 | 0.010 |
| 4,000 | 0.39 | 0.040 |
| 8,000 | 1.57 | 0.16 |
| 16,000 | 6.34 | 0.63 |
| 32,000 | 27.7 | 2.59 |
| 64,000 | ≈ 111 (estimated, not run) | 9.99 |

On sorted data, n = 32,000 takes **27.7 seconds**, while the improved sort takes **0.04 seconds**, which is about 660 times faster. At 64,000 the basic sort would need almost 2 minutes.

![Figure 2](figures/fig2_quadratic.png)

### 4.2 Why the slow case is slow: T(n) = T(n − 1) + Θ(n)

With sorted input `[1, 2, …, n]` and the last element as pivot:

- The pivot is the **largest** value. Partitioning compares it with all n − 1 other items, which costs Θ(n).
- Every item is ≤ pivot, so the left part has **n − 1** items and the right part has **0**.
- The left part is still sorted, so the same thing happens again on the next call.

This gives the recurrence:

T(n) = T(n − 1) + cn

Expanding it:

T(n) = cn + c(n − 1) + c(n − 2) + … + c·1 = c · n(n + 1)/2 = **Θ(n²)**

The number of comparisons is exactly n(n − 1)/2. For n = 64,000 that is about **2.05 billion** comparisons.

There are also n nested calls (one per level), so the **stack depth is Θ(n)**. This is why Python crashes before the n² time even becomes a problem.

My measurements match this. When n doubles, the time goes up by ×4.0 to ×4.4 (Table 4), and the dashed n² lines in Figure 2 fit the data closely.

In the good case (the average case analysis), the pivot splits the list into two roughly equal halves: T(n) = 2T(n/2) + Θ(n) = Θ(n log n). A random pivot gives this split *on average for every input*, because the "luck" now comes from the random number generator and not from the data.

### 4.3 Choosing the cutoff (n = 100,000 random values)

Each cutoff was run 15 times. The cutoffs were run in turn (round-robin) so that any slowdown of the machine affected all of them equally.

**Table 5. Effect of the cutoff**

| cutoff | median (ms) | fastest run (ms) |
|---:|---:|---:|
| 1 | 198.2 | 184.5 |
| 4 | 179.9 | 167.7 |
| 8 | 169.6 | 157.8 |
| **16** | **170.0** | **150.5** |
| 32 | 167.2 | 154.8 |
| 64 | 187.3 | 173.4 |

![Figure 3](figures/fig3_cutoff.png)

Cutoffs 8, 16 and 32 are all about the same (167–170 ms). The difference between them (about 2%) is much smaller than the run-to-run noise (standard deviation about 28 ms). A cutoff that is too small (1) or too large (64) is clearly slower.

**I chose cutoff = 16.** It is in the middle of the best range, it had the fastest single run, and it is about **14% faster than cutoff = 1** (no insertion sort).

### 4.4 Best version against Python's `sorted()` (n = 100,000)

**Table 6. Improved quicksort (cutoff 16) against `sorted()`, median of 5 runs**

| input | improved (ms) | sorted() (ms) | improved is slower by | comparisons: improved | comparisons: sorted() |
|---|---:|---:|---:|---:|---:|
| random | 167.0 | 16.3 | ×10.3 | 3,193,587 | 1,531,848 |
| already sorted | 155.6 | 1.24 | ×126 | 3,064,029 | 99,999 |
| duplicates 0–9 | 22.6 | 6.2 | ×3.7 | 480,410 | 714,771 |

`sorted()` is always faster. I counted comparisons with a small wrapper class to see why (see Section 5, question 3).

---

## 5. Part D: Critical Reflection (about 370 words)

**1. Why did the basic quicksort fail on sorted data, and which assumption was broken?**
The average-case analysis assumes that **all input orders are equally likely**, so the pivot is usually somewhere in the middle. Real bank data breaks this assumption: it often arrives already sorted, and it has many equal amounts. With the last element as pivot, sorted data always gives the worst split (n − 1 and 0). This gives T(n) = T(n − 1) + Θ(n) = Θ(n²) and a recursion depth of n. In my tests it crashed at n = 1,000 and, with the limit lifted, needed 27.7 s for 32,000 items. A random pivot moves the randomness into the algorithm, so no input order is bad any more. I also found that a random pivot does **not** fix duplicates (still 10.1 s at n = 64,000), so a three-way partition was needed as well.

**2. Insertion sort is Θ(n²). Why does it make quicksort faster?**
Big-O only describes large n. For a part of 16 items, n² is small, and insertion sort has very low overhead: no function calls, no random numbers, and only simple shifts. Near the bottom of the recursion, quicksort makes a huge number of tiny calls, and each call costs more than the actual sorting. Stopping at 16 items removes most of these calls. My results show this: cutoff 1 took 198 ms and cutoff 16 took 170 ms. At cutoff 64 the n² cost starts to show again (187 ms).

**3. Why is `sorted()` still faster? Algorithm or language?**
On random data `sorted()` was 10.3 times faster. It used 1.53 million comparisons against my 3.19 million, so the **algorithm** explains about ×2.1. Timsort uses fewer comparisons, and my three-way partition uses two comparisons per item. The rest (about ×5) is the **language**. My code runs as Python bytecode and costs about 52 ns per comparison, while `sorted()` runs in C at about 11 ns. On sorted data the algorithm matters most: Timsort sees one sorted "run" and needs only n − 1 = 99,999 comparisons (×126 faster). On duplicates I used *fewer* comparisons than `sorted()` but was still 3.7 times slower, so that difference is entirely the language.

---

## 6. How to reproduce

```bash
python -m pytest -v test_sorts.py   # Part B: 48 tests
python experiments.py               # Part C: writes results.json (~5 minutes)
python make_figures.py              # writes figures/*.png
```

Timings are from a shared cloud machine. The exact numbers will be different on another computer, but the growth rates and the crash points should be the same.
