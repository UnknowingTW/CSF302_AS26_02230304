# Assignment 2: Closest Pair of Camera Traps

**Unit:** 2 to 4, Asymptotic analysis, recurrences, divide and conquer
**Files:** `closest.py`, `test_closest.py`, `report.md` (this file), `timing_loglog.png`, `crossover.png`
**Machine:** x86-64 Linux, Python 3.12.3 (pure Python, no NumPy), one core. Timings use `time.perf_counter()`.

---

## 1. Implementation summary (Part A)

**`closest_pair_brute(points)`** compares every pair `(i, j)` with `i < j` and keeps the smallest squared distance. There are n(n−1)/2 pairs, so it is Θ(n²). It takes the square root once, at the end.

**`closest_pair(points)`** is divide and conquer:

1. Sort the indices by x once, which costs Θ(n log n).
2. `solve(lo, hi)` handles `order[lo:hi]`. If there are 3 or fewer points it uses brute force. Otherwise it splits at `mid`, takes the dividing line `x = x[order[mid]]`, and recurses on both halves.
3. Each call returns its points sorted by y, so the merge step is linear. No re-sorting from scratch is needed.
4. Let δ be the smaller of the two half-answers. Keep only points with |x − mid_x| < δ (the strip, already in y order). For each strip point, compare only with the points above it while the y-gap is less than δ. Packing arguments show at most about 7 points can pass that test, so the strip is checked in Θ(n).
5. Distances are compared squared (no `sqrt` in the loops). The function returns `(d, i, j)` with `i < j`, using the original input indices.

Inputs with fewer than 2 points raise `ValueError`.

## 2. Testing (Part B)

`python -m unittest -v` runs 12 tests, all passing.

| Requirement | Test |
|---|---|
| ≥ 500 random inputs of 2 to 50 points vs brute force | `test_random_against_brute` (1,000 integer inputs, small coordinate ranges to force ties and duplicates), `test_random_floats_against_brute` (500), `test_distances_below_one` (500) |
| Exactly 2 points | `test_exactly_two_points` (also given in reverse order) |
| Duplicate points, answer 0 | `test_duplicates` (one duplicate pair, ten identical points, two identical points) |
| All points on one vertical line | `test_vertical_line`, plus 200 random vertical-line inputs; `test_horizontal_line` as a companion |
| Closest pair across the dividing line | `test_closest_pair_across_dividing_line`: each half has best distance 10, the true answer (4,50)–(5,50) has distance 1. It is repeated on 50 shuffled orderings. `test_pair_on_the_dividing_line_itself` covers a pair sitting on the line. |

Also tested: the example from the brief, negative coordinates, and the error cases.

Because ties are possible, the random tests compare the **distance** with brute force and check that the returned `i < j` and `d == dist(points[i], points[j])`. They do not insist on identical indices.

## 3. Analysis (Part C)

### 3.1 Recurrence and Master Method

Let T(n) be the time for n points.

- Two recursive calls on n/2 points each: 2T(n/2)
- Splitting, the y-merge, building the strip, and the strip scan: Θ(n)
- Base case (n ≤ 3): Θ(1)

**T(n) = 2T(n/2) + Θ(n)**

Master Method: a = 2, b = 2, f(n) = Θ(n). Then n^(log_b a) = n^(log₂ 2) = n¹ = n, so f(n) = Θ(n^(log_b a)). This is **Case 2**, giving

**T(n) = Θ(n log n)**

The initial sort by x adds Θ(n log n) once, which does not change the result. Re-sorting the strip by y inside every call would give T(n) = 2T(n/2) + Θ(n log n) = Θ(n log² n). This is why the code passes the y-sorted lists up the recursion instead.

Brute force: T(n) = Θ(n²).

### 3.2 Timing table

Random points, uniform in [0, 100000)². One run per size. Both functions were checked to return the same distance wherever both ran.

| n | Divide & conquer (s) | Brute force (s) | Speed-up |
|---:|---:|---:|---:|
| 1,000 | 0.0030 | 0.0432 | 14.6× |
| 2,000 | 0.0062 | 0.1701 | 27.5× |
| 4,000 | 0.0176 | 0.6261 | 35.5× |
| 8,000 | 0.0331 | 2.397 | 72× |
| 16,000 | 0.0570 | 9.373 | 164× |
| 32,000 | 0.1294 | 43.13 | 333× |
| 64,000 | 0.4801 | stopped at 60 s limit | n/a |

At n = 64,000 brute force was cut off by the 60-second rule. Extrapolating the observed ×4 per doubling gives roughly 170 s.

![Log-log timing graph](timing_loglog.png)

*Figure 1. Running time against n on log-log axes. Brute force has slope ≈ 2 (fit over 1,000 to 32,000: 1.99). Divide and conquer has slope ≈ 1.2, as expected for n log n over this range.*

### 3.3 Crossover point

I timed both functions for n = 4 to 300. For each n I took the median of repeated runs on 5 different random inputs, so that one slow run from the operating system does not decide the answer.

| n | 10 | 20 | 30 | 38 | 40 | 50 | 70 | 100 | 200 | 300 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| D&C (µs) | 10.5 | 23.3 | 39.2 | 48.8 | 50.8 | 64.2 | 106.5 | 147.5 | 337.8 | 643.1 |
| Brute (µs) | 3.8 | 13.2 | 28.7 | 45.7 | 51.2 | 78.9 | 151.9 | 315.7 | 1268.9 | 3092.3 |

![Small-n comparison](crossover.png)

*Figure 2. Small-n timings. The lines meet at about n = 40.*

Brute force wins for every tested n ≤ 38. Divide and conquer is faster at n = 40 and at every larger size tested. On my machine **the crossover is n ≈ 40** (between 38 and 40). The two are within a few microseconds there, so the exact value could move by a few points on another run or machine. A few single points (for example n = 75, 80, 280) show spikes of one or two hundred microseconds that I attribute to operating-system noise. They do not change the conclusion.

---

## 4. Critical reflection (Part D)

**Q1. Did measured growth match the recurrence?** Mostly yes. For brute force, each doubling of n multiplied the time by 3.7 to 4.6 (expected 4), and the fitted log-log slope was 1.99. For divide and conquer, Θ(n log n) predicts a doubling ratio of 2·log(2n)/log(n), which is about 2.1 to 2.2 in this range. I measured 1.7 to 2.9, and 3.7 for the last doubling (32,000 to 64,000). That last value is clearly above the prediction. I only ran each size once, so I cannot separate a real effect from noise. My guess is memory behaviour (garbage collection on many temporary lists), but I did not test this. The overall slope of about 1.2 is far from 2, so the n log n shape holds even though individual ratios are noisy.

**Q2. Why is brute force faster for small n?** Big-O hides constants. Brute force does a few arithmetic operations per pair and allocates nothing. From the table, it costs about 0.07 µs per pair at both n = 20 and n = 300. Divide and conquer does the same kind of work but also sorts, builds lists, makes many recursive calls, and filters a strip at every level. Its cost is about 0.26 µs per n·log₂ n, roughly 4 times the constant. Setting 0.07·n(n−1)/2 equal to 0.26·n·log₂ n gives n − 1 ≈ 7.5·log₂ n, which is true near n ≈ 40, matching the measured crossover. The quadratic term only wins once n is big enough to overcome the larger constant.

**Q3. Which edge case was hardest, and how did testing help?** The strip step was the hardest, because a wrong strip still gives correct answers on many random inputs. To check how good my tests were, I deliberately broke the code. Deleting the strip scan made 7 of the 11 tests fail, including the across-the-line test and the on-the-line test, so those tests do detect it. A second mutation, comparing `dy` instead of `dy*dy` in the strip loop, passed all of my original tests. That is a units mistake that only matters when distances are below 1, because then d² < d. I added `test_distances_below_one` (coordinates in [0, 0.5]), and it now fails on that mutation. Testing against brute force is only as strong as the input range, so scale must vary too.
