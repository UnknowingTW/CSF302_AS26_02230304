# Lab 05 Report: Sorting Algorithms

**Course:** CSF302 | **Student:** Tandin Wangchuk | **Notes:** 5.3 Quicksort, 5.4 Randomised Quicksort, 5.5 Counting Sort, 5.6 Radix Sort, 5.7 Counting Inversions

I wrote three Python programs for this lab: `lab05_q1_quicksort.py`, `lab05_q2_linear_sorts.py` and `lab05_q3_inversions.py`. Each program checks its own answers against Python's `sorted()` or against a second method, then runs the experiments and saves a graph. All times were measured on my own computer, so another machine will give different numbers. The patterns will be the same.

---

## Q1: Quicksort Variants

### Aim
To compare four versions of quicksort on four kinds of input, and to find out which version becomes Θ(n²) on which input.

### Method
I wrote four variants:

1. **Lomuto:** Lomuto partition with the last element as pivot.
2. **Hoare:** Hoare partition with the middle element as pivot.
3. **Randomised:** a random element is swapped to the end, then Lomuto partition is used.
4. **Three-way:** Dutch national flag partition (smaller / equal / larger than the pivot), with the middle element as pivot.

In every variant I recursed on the **smaller** part and used a loop for the **larger** part. This keeps the recursion depth at about log₂n or less, so sorted input did not break the recursion limit.

I used four input types and five sizes (1,000, 2,000, 4,000, 8,000 and 16,000):
- **random:** random numbers from 0 to 1,000,000
- **sorted:** 1, 2, 3, ..., n
- **reverse:** n, n−1, ..., 1
- **duplicates:** random numbers from 0 to 9 only

**Counting comparisons.** I counted every comparison between two array elements. Three-way quicksort makes a "smaller than" test and then, if needed, a "larger than" test, so it counts 1 or 2 per element. I used one run for each cell in the tables. I first tested that all four variants sorted every input type correctly.

### Results
Each cell shows **comparisons (time in seconds)**.

**Random input**

| n | Lomuto | Hoare | Randomised | Three-way |
|---:|---:|---:|---:|---:|
| 1,000 | 10,250 (0.0006) | 14,808 (0.0008) | 10,402 (0.0008) | 16,717 (0.0010) |
| 2,000 | 24,685 (0.0013) | 30,212 (0.0017) | 22,595 (0.0017) | 37,787 (0.0023) |
| 4,000 | 55,673 (0.0031) | 65,952 (0.0036) | 54,019 (0.0038) | 88,789 (0.0058) |
| 8,000 | 117,992 (0.0065) | 147,137 (0.0081) | 117,521 (0.0090) | 193,524 (0.0121) |
| 16,000 | 265,972 (0.0164) | 320,542 (0.0172) | 256,209 (0.0176) | 396,236 (0.0258) |

**Sorted input**

| n | Lomuto | Hoare | Randomised | Three-way |
|---:|---:|---:|---:|---:|
| 1,000 | 499,500 (0.0274) | 10,975 (0.0007) | 10,759 (0.0008) | 13,754 (0.0009) |
| 2,000 | 1,999,000 (0.1153) | 23,951 (0.0012) | 23,092 (0.0017) | 30,664 (0.0021) |
| 4,000 | 7,998,000 (0.5858) | 51,903 (0.0025) | 51,333 (0.0037) | 67,633 (0.0043) |
| 8,000 | 31,996,000 (2.1477) | 111,807 (0.0056) | 124,145 (0.0093) | 147,869 (0.0103) |
| 16,000 | 127,992,000 (8.4546) | 239,615 (0.0115) | 271,963 (0.0176) | 320,745 (0.0206) |

**Reverse sorted input**

| n | Lomuto | Hoare | Randomised | Three-way |
|---:|---:|---:|---:|---:|
| 1,000 | 499,500 (0.0203) | 10,976 (0.0007) | 10,778 (0.0010) | 13,651 (0.0010) |
| 2,000 | 1,999,000 (0.0854) | 23,952 (0.0014) | 25,423 (0.0019) | 30,494 (0.0021) |
| 4,000 | 7,998,000 (0.3545) | 51,904 (0.0032) | 55,043 (0.0042) | 67,311 (0.0047) |
| 8,000 | 31,996,000 (1.3783) | 111,808 (0.0044) | 117,545 (0.0064) | 147,250 (0.0075) |
| 16,000 | 127,992,000 (5.5654) | 239,616 (0.0105) | 258,134 (0.0143) | 319,712 (0.0172) |

**Many duplicates (values 0 to 9)**

| n | Lomuto | Hoare | Randomised | Three-way |
|---:|---:|---:|---:|---:|
| 1,000 | 53,950 (0.0011) | 12,833 (0.0006) | 53,437 (0.0014) | 5,264 (0.0002) |
| 2,000 | 206,103 (0.0041) | 27,102 (0.0014) | 208,307 (0.0048) | 10,362 (0.0004) |
| 4,000 | 815,537 (0.0152) | 57,599 (0.0029) | 811,913 (0.0171) | 23,207 (0.0010) |
| 8,000 | 3,228,283 (0.0650) | 122,090 (0.0060) | 3,228,117 (0.0591) | 38,493 (0.0018) |
| 16,000 | 12,855,522 (0.2515) | 262,140 (0.0162) | 12,859,765 (0.2867) | 87,885 (0.0042) |

![Q1 plot](lab5_q1_plot.png)

*Figure 1: Comparisons (top row) and time (bottom row) against n, on a log-log scale. In the duplicates graphs, the Lomuto and Randomised lines are on top of each other.*

### Which variant becomes Θ(n²), and why

**Lomuto (last pivot) on sorted and reverse sorted input.** On sorted input the last element is the largest, so every element goes to the left part and the right part is empty. Each round removes only one element and does n−1, n−2, ... comparisons. The total is exactly n(n−1)/2. For n = 1,000 this is 499,500, which is the number in the table. At n = 16,000 it took 127,992,000 comparisons and 8.5 seconds, while Hoare needed 239,615 comparisons and 0.01 seconds. Reverse sorted input is the same, except that the pivot is the smallest element. When n doubled, the comparisons went up by 4 times, which shows n² growth.

**Lomuto and Randomised on many duplicates.** Both use a two-way partition, which puts all elements equal to the pivot on the same side. Each group of equal values then behaves like a sorted input. With 10 different values there are about n/10 equal elements in each group, so the cost is about 10 × (n/10)²/2 = n²/20. For n = 16,000 this is 12.8 million, and I measured 12.86 million. This is much smaller than n²/2, but it still grows like n². The random pivot does not help here, because the problem comes from equal keys and not from a bad pivot. Randomised quicksort was fine on sorted and reverse sorted input, since a random pivot is rarely the largest or smallest element.

**Hoare (middle pivot) and Three-way did not degrade** on any of my four input types. The middle element of a sorted array is the median, so the split is even. Hoare's scans stop on elements equal to the pivot and swap them, so equal keys are spread over both sides and the split stays balanced. Three-way quicksort puts all elements equal to the pivot in the middle and never looks at them again. This is why it was fastest on duplicates (87,885 comparisons against 12.9 million for Lomuto).

**Pivot choice matters, not only the partition method.** As an extra test with n = 2,000, I changed Hoare to use the *first* element as pivot. It then needed 2,002,998 comparisons on sorted input and 2,003,998 on reverse sorted input (about n²/2), but only 34,304 on random input. So Hoare with a bad pivot also becomes Θ(n²). My middle-pivot version could still be hit by a specially built input, but not by the four types in this lab.

**Other observations.**
- On random input all four variants grew like n log n, as expected. When n doubled, the comparisons were a little more than double.
- Three-way used more comparisons and time on random input (396,236 against about 260,000 for Lomuto at n = 16,000). This is partly because I count two tests for many elements. It costs more when there are few duplicates.
- Sorted input was easier than random input for Hoare, Randomised and Three-way. A good pivot on already-ordered data gives an even split.

### Conclusion
Lomuto with the last pivot degrades to Θ(n²) on sorted, reverse sorted and duplicate-heavy input. Randomised quicksort fixes the sorted cases but not the duplicates. Hoare with a middle pivot and three-way quicksort stayed at n log n or better on all four inputs, and three-way was best for many duplicates.

---

## Q2: Counting Sort and Radix Sort

### Aim
To implement counting sort and radix sort and find out when they are faster than merge sort and when they are slower.

### Method
- **Counting sort:** for integer keys from 0 to k. I counted each key, turned the counts into starting positions (prefix sums), and then placed the items by going through the input from left to right. This keeps equal keys in their original order, so the sort is stable. Time is O(n + k).
- **LSD radix sort:** I sorted by the last digit first, then the next digit, and so on, using counting sort for each digit. I used two bases: base 10 and base 256.
- **Merge sort:** I used a standard top-down merge sort written in the same file.
- For counting sort I fixed n = 100,000 and used k = 10, 10³, 10⁵ and 10⁷. For radix sort I fixed k = 10⁹ and used n from 10,000 to 1,000,000. All sorted outputs were checked against Python's `sorted()`.

### Stability test
I sorted pairs (key, original index) by key only. The input had 14 pairs with keys from 0 to 3:

- Input: (1,0), (2,1), (3,2), (1,3), (1,4), (0,5), (0,6), (1,7), (1,8), (1,9), (3,10), (0,11), (3,12), (3,13)
- Output: (0,5), (0,6), (0,11), (1,0), (1,3), (1,4), (1,7), (1,8), (1,9), (2,1), (3,2), (3,10), (3,12), (3,13)

Inside each key, the original indices stay in increasing order (for key 1: 0, 3, 4, 7, 8, 9). The sort is stable. I ran the same check on 100,000 pairs with keys from 0 to 50, and it also passed. Radix sort needs this property. Without it, the order made by earlier digits would be lost when a later digit is sorted.

### Results

**Table 1: Counting sort against merge sort, n = 100,000**

| k | Counting sort (s) | Merge sort (s) |
|---:|---:|---:|
| 10 | 0.0117 | 0.1443 |
| 1,000 | 0.0097 | 0.1471 |
| 100,000 | 0.0387 | 0.1934 |
| 10,000,000 | 0.8852 | 0.1477 |

**Table 2: Radix sort against merge sort, k = 10⁹**

| n | Radix, base 10 (s) | Radix, base 256 (s) | Merge sort (s) |
|---:|---:|---:|---:|
| 10,000 | 0.013 | 0.006 | 0.010 |
| 20,000 | 0.028 | 0.011 | 0.022 |
| 50,000 | 0.090 | 0.063 | 0.083 |
| 100,000 | 0.242 | 0.106 | 0.143 |
| 200,000 | 0.338 | 0.135 | 0.344 |
| 500,000 | 0.901 | 0.408 | 1.016 |
| 1,000,000 | 1.660 | 0.755 | 1.969 |

![Q2 plot](lab5_q2_plot.png)

*Figure 2: Left: counting sort against merge sort for different k. Right: radix sort and merge sort for different n.*

### When the linear-time sorts win and lose

**Counting sort** is fast when k is small compared with n. For k = 10 it was about 12 times faster than merge sort, and for k = 10⁵ (about the same as n) it was still 5 times faster. For k = 10⁷ it was about 6 times *slower*. It must make and scan an array of 10 million counters, even though there are only 100,000 items. The merge sort time did not depend on k. The counting sort time stays almost flat while k is small, because the work for n items is the same, and then grows with k once k is much bigger than n. Counting sort also needs O(n + k) extra memory.

**Radix sort** with base 256 was faster than merge sort for every n I tried. At n = 1,000,000 it took 0.755 s against 1.969 s, which is about 2.6 times faster. Keys up to 10⁹ have 4 digits in base 256, so it needs only 4 passes. Merge sort needs about log₂n passes, which is about 20 for a million items. Radix sort with **base 10** needs 10 passes for the same keys. It was slower than merge sort for n up to 100,000 and only a little faster for large n (0.901 s against 1.016 s at 500,000). A bigger base means fewer passes, and a count array of 256 numbers is still very small.

**In general, linear-time sorts lose when:**
- the key range k is much bigger than n (counting sort),
- there are too many digits or passes for the value of n (radix sort with a small base),
- n is small, because the fixed cost of each pass is not paid back,
- the keys are not integers, or they cannot be broken into digits easily,
- extra memory is a problem.

They win when n is large and the keys are small integers or have only a few digits. Python's interpreter also affects the constants here, so the exact crossover points on another language or machine will be different.

### Conclusion
Counting sort is O(n + k), and radix sort is O(d(n + b)) with d passes in base b. They beat the O(n log n) merge sort only when k, d and b are small compared with n.

---

## Q3: Counting Inversions

### Aim
To count the inversions in an array (pairs i < j with a[i] > a[j]) in two ways, and to use this to measure how similar two rankings are.

### Method
- **Brute force:** I checked every pair, so there are n(n−1)/2 checks. Time is O(n²).
- **Merge sort based:** I counted inversions while merging. When an element from the right half is placed before the elements left in the left half, it forms an inversion with every one of them. I added the number of remaining left elements each time. Equal values are not counted as inversions. Time is O(n log n).
- **Kendall tau distance:** this is the number of pairs of movies that two users put in a different order. I relabelled the movies with the positions in user 1's list, wrote user 2's list with these positions, and counted the inversions of that list.

### Checks
- On 300 random arrays (sizes up to 2,000, some with many duplicates), both methods gave the same answer every time.
- A sorted array gave 0, a reverse sorted array of 100 gave 4,950 (which is 100 × 99 / 2), and an array of equal values gave 0.

### Timing results
I stopped the brute-force method when the next run was expected to take more than 60 seconds. I estimated this by assuming that the time grows with n².

| n | Brute force (s) | Merge-sort based (s) |
|---:|---:|---:|
| 1,000 | 0.013 | 0.001 |
| 2,000 | 0.056 | 0.003 |
| 5,000 | 0.397 | 0.007 |
| 10,000 | 1.815 | 0.010 |
| 20,000 | 7.400 | 0.047 |
| 50,000 | 41.362 | 0.084 |
| 100,000 | stopped (over 60 s) | 0.179 |
| 200,000 | stopped (over 60 s) | 0.379 |
| 500,000 | stopped (over 60 s) | 1.236 |
| 1,000,000 | stopped (over 60 s) | 2.679 |

![Q3 plot](lab5_q3_plot.png)

*Figure 3: Time for counting inversions against n (log-log scale).*

At n = 50,000 the brute-force method already needed 41 seconds, which is about 500 times longer than the merge-based method (0.084 s). Doubling n made the brute-force time grow by about 4 times. The merge-based time grew a little faster than n (the small runs are noisy), as expected for n log n. The merge-based method counted the inversions of a million numbers in under 3 seconds.

### Kendall tau distance between two users
The program asks for 10 movie names (or uses a default list), then asks each user to type the movie numbers from favourite to least favourite. It rejects input that is not a list of the numbers 1 to 10, each used once. It prints:

- the Kendall tau distance d, from 0 to 45 (45 = 10 × 9 / 2 pairs),
- a brute-force check of d,
- the Kendall tau coefficient τ = 1 − 2d / 45, from 1 (same order) to −1 (opposite order),
- the similarity 100 × (1 − d / 45) percent.

| Test | User 1 | User 2 | d | τ | Similarity |
|---|---|---|---:|---:|---:|
| Nearly the same | 1 2 3 4 5 6 7 8 9 10 | 2 1 3 5 4 6 7 9 8 10 | 3 | 0.867 | 93.3% |
| Identical | 3 1 4 2 5 6 7 8 9 10 | 3 1 4 2 5 6 7 8 9 10 | 0 | 1.000 | 100% |
| Opposite | 1 2 3 4 5 6 7 8 9 10 | 10 9 8 7 6 5 4 3 2 1 | 45 | −1.000 | 0% |
| Mixed | 9 3 7 1 10 2 5 8 4 6 | 4 9 1 7 2 10 6 3 8 5 | 18 | 0.200 | 60% |

In the first row, user 2 swapped three neighbouring pairs, so the distance is 3, which is what I expected. In every case the merge-based answer matched the brute-force check. In the last test the program first rejected a short list ("1 2 3") and asked again.

### Conclusion
The merge-sort method is far better for large inputs: it takes O(n log n) while brute force takes O(n²). Because the Kendall tau distance is an inversion count, it can be found quickly even for long rankings.

---

## Summary

| Algorithm | Best / typical time | Worst case | Note |
|---|---|---|---|
| Quicksort, Lomuto (last pivot) | O(n log n) on random | Θ(n²) on sorted, reverse and many duplicates | Simple, but a poor pivot is costly |
| Quicksort, Hoare (middle pivot) | O(n log n) | Θ(n²) with a bad pivot (for example the first element on sorted input) | Handles duplicates well |
| Randomised quicksort | O(n log n) expected | Θ(n²) on many duplicates (two-way partition) | Fixes sorted and reverse input |
| Three-way quicksort | O(n log n); about O(nk) with k distinct values | O(n²) only for a bad pivot | Best for many duplicates |
| Counting sort | O(n + k) | O(n + k) | Needs small k; stable |
| LSD radix sort | O(d(n + b)) | O(d(n + b)) | Needs a stable digit sort |
| Brute-force inversions | O(n²) | O(n²) | Fine only for small n |
| Merge-based inversions | O(n log n) | O(n log n) | Also gives Kendall tau distance |
