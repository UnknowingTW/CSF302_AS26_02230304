# Lab 3: Divide and Conquer

**Module:** CSF302, Unit 4
**Files:** `q1_matrix.py`, `q2_karatsuba.py`, `q3_search.py`, `demo_input.txt`, `out_q1.txt` … `out_q3.txt`
**Setup:** Python 3.13 (pure Python, no NumPy), one shared cloud machine. Every number below was printed by the programs. Times are in milliseconds (ms) and are the best of several runs.

---

## Q1. Matrix Multiplication: Strassen vs Traditional

### Method

- **Traditional:** three nested loops, n³ scalar multiplications.
- **Strassen:** split each matrix into four n/2 blocks and make **7** recursive multiplications (instead of 8), using extra additions and subtractions.
- `strassen(A, B, cutoff)` uses the traditional method when n ≤ cutoff. `cutoff = 1` is pure Strassen.
- Sizes: 2, 4, 8, …, 128. Matrices can be typed in (`read_matrix`, rows on separate lines) or generated randomly.

### Q1.5 Display and check

Manual 4 × 4 input. Both methods print the same result:

```
A x B =    16    22    12    10
           40    50    28    34
           64    78    44    58
           88   106    60    82
match: True   (traditional 64 multiplications, Strassen 49)
```

Further checks: Strassen equalled the traditional answer in **280 / 280** random tests (sizes 2 to 128, cutoffs 1, 2, 8 and 32). Results are exact because the matrices hold integers.

### Q1.6 Scalar multiplications and time (pure Strassen)

| n | Traditional mults (n³) | Strassen mults (7^log₂n) | Saving | Traditional time (ms) | Strassen time (ms) |
|---:|---:|---:|---:|---:|---:|
| 2 | 8 | 7 | 12.5% | 0.001 | 0.010 |
| 4 | 64 | 49 | 23.4% | 0.003 | 0.080 |
| 8 | 512 | 343 | 33.0% | 0.023 | 0.607 |
| 16 | 4,096 | 2,401 | 41.4% | 0.178 | 4.473 |
| 32 | 32,768 | 16,807 | 48.7% | 1.397 | 31.725 |
| 64 | 262,144 | 117,649 | 55.1% | 11.442 | 225.062 |
| 128 | 2,097,152 | 823,543 | 60.7% | 92.567 | 1,638.534 |

**What this shows**
- The **number of multiplications** matches the theory. Traditional grows ×8 each time n doubles. Strassen grows ×7. The saving gets bigger as n grows (12.5% → 60.7%).
- **But pure Strassen is much slower in real time** (about 18 times slower at n = 128). Strassen does 7 multiplications but also **18 matrix additions or subtractions** per split, plus lots of list slicing and copying. In pure Python these cost a lot. At small sizes the extra work is larger than the multiplications saved.
- Why the counts follow 7^k: T(n) = 7·T(n/2) + Θ(n²), which solves to Θ(n^log₂7) = Θ(n^2.807), against Θ(n³).

### Cutoff experiment (time in ms, best of 5)

| Size | c=1 | c=2 | c=4 | c=8 | c=16 | c=32 | c=64 | Traditional | Fastest |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 32 | 33.59 | 10.16 | 4.24 | 2.35 | 1.68 | – | – | 1.46 | traditional |
| 64 | 237.61 | 72.83 | 31.47 | 18.40 | 13.40 | 11.82 | – | 11.97 | cutoff 32 |
| 128 | 1608.27 | 497.60 | 217.35 | 134.75 | 96.54 | **87.62** | 89.00 | 93.31 | **cutoff 32** |

Scalar multiplications at n = 128 for each cutoff:

| cutoff | 1 | 2 | 4 | 8 | 16 | 32 | 64 | traditional |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mults | 823,543 | 941,192 | 1,075,648 | 1,229,312 | 1,404,928 | 1,605,632 | 1,835,008 | 2,097,152 |

**Fastest cutoff: 32.** Time falls steadily as the cutoff grows from 1 to 32, then goes up again at 64 (89.0 ms, which is closer to the traditional method).

**An honest note:** the gain is small. At n = 128, cutoff 32 is about 6% faster than the traditional method (87.6 against 93.3 ms). At n = 64 it is only 1% faster, and that is within the normal run-to-run noise. So in my Python code, **Strassen only just breaks even at n = 128, and only with a big cutoff.** Interesting detail: a bigger cutoff needs *more* multiplications (1.6 million at cutoff 32 against 0.8 million for pure Strassen) but it is *faster*, because the multiplications are cheap and the extra additions and copying that Strassen does at small sizes are expensive. Strassen should pay off more clearly at sizes beyond this lab's range, and in a language where additions are cheaper than here.

---

## Q2. Karatsuba Large-Integer Multiplication

### Method

- Numbers are **lists of decimal digits, least significant first**, so `[3,2,1]` means 123. No built-in big-integer arithmetic is used inside the algorithms. Python's `int` is used only to check the answers.
- **Traditional (grade-school):** every digit of one number times every digit of the other, n² digit multiplications.
- **Karatsuba:** write x = x₁·10^h + x₀ and y = y₁·10^h + y₀. Then compute only **3** products: x₀y₀, x₁y₁ and (x₀+x₁)(y₀+y₁). The middle term is (x₀+x₁)(y₀+y₁) − x₀y₀ − x₁y₁.
- **Padding:** in every recursive call both numbers are padded to the same, even length. The sums x₀+x₁ and y₀+y₁ can have **one extra digit** because of a carry, and the next call pads them again.
- **Base case:** 4 digits or fewer use grade-school multiplication.

### Q2.6 Verification

Example with 30-digit numbers (typed in): both methods give `121932631137021795226185032733622923332237463801111263526900`, which also equals Python's own answer. Grade-school used 900 digit multiplications and Karatsuba 434.

Karatsuba, grade-school and Python's `int` agreed in **280 / 280** test cases, for sizes 8 to 1024. The cases included random numbers, all nines (the most carries), `1000…0`, times 0, times 1, and operands of different lengths.

### Q2.7 Digit multiplications and time

| Digits | Grade-school mults | Karatsuba mults | Karatsuba ÷ school | Grade-school time (ms) | Karatsuba time (ms) |
|---:|---:|---:|---:|---:|---:|
| 8 | 64 | 54 | 0.84 | 0.01 | 0.02 |
| 16 | 256 | 158 | 0.62 | 0.03 | 0.07 |
| 32 | 1,024 | 445 | 0.43 | 0.10 | 0.21 |
| 64 | 4,096 | 1,393 | 0.34 | 0.36 | 0.71 |
| 128 | 16,384 | 4,228 | 0.26 | 1.46 | 2.26 |
| 256 | 65,536 | 12,518 | 0.19 | 6.18 | 6.71 |
| 512 | 262,144 | 37,776 | 0.14 | 26.16 | **20.42** |
| 1024 | 1,048,576 | 114,159 | 0.11 | 107.54 | **62.33** |
| 2048 (extra) | 4,194,304 | 341,530 | 0.08 | 442.75 | 188.93 |
| 4096 (extra) | 16,777,216 | 1,025,900 | 0.06 | 1,828.90 | 567.14 |

**What this shows**
- **Digit multiplications:** grade-school grows ×4 each time the size doubles. Karatsuba grows about **×3** (e.g. 37,776 → 114,159 is ×3.02). This follows T(n) = 3·T(n/2) + Θ(n) = Θ(n^log₂3) = Θ(n^1.585).
- **Karatsuba uses fewer multiplications from 8 digits on.** At 1024 digits it uses only 11% of grade-school's count.
- **In real time, Karatsuba is slower for small numbers and faster for large ones.** The crossover is **between 256 and 512 digits** (256 digits: 6.7 against 6.2 ms; 512 digits: 20.4 against 26.2 ms). Below that, the extra additions, subtractions, padding and list copying cost more than the multiplications saved. At 4096 digits Karatsuba is about 3.2 times faster.
- **The counts are a little higher than the ideal 3^k × 16.** For 8 digits the ideal is 48 but I measured 54. The reason is the carry: x₀+x₁ can have an extra digit, so the third product works on slightly larger numbers (e.g. 5 × 5 instead of 4 × 4 digits at the base case).

---

## Q3. Binary Search vs Ternary Search (Menu-Driven Program)

`q3_search.py` has the menu. Run `python q3_search.py` (or `python q3_search.py 4` to fix the random seed). The demo session `demo_input.txt` is saved in `out_q3.txt`. Both searches found the right answer in **404,000 / 404,000** checks (2,000 random arrays, every key from −1 to 200, including empty arrays).

### How comparisons are counted

This follows the two recurrences in the question.
- **Binary search**, one round: `a[mid] == key` and `key < a[mid]` → **2 comparisons**.
- **Ternary search**, one round: two probe points, `mid1` and `mid2`. Each one gets an `==` test and a `<` test → up to **4 comparisons**.
- A search stops as soon as an `==` test succeeds.

### Demo session (n = 20, array shown by option 2)

```
[10, 30, 34, 46, 52, 78, 112, 120, 140, 148, 154, 184, 202, 204, 244, 266, 274, 280, 368, 390]
Binary  search key 266 : found at index 15  (7 comparisons)
Ternary search key 266 : found at index 15  (5 comparisons)
Binary  search key 390 : found at index 19  (9 comparisons)
Ternary search key 390 : found at index 19  (9 comparisons)
Binary  search key 11  : not found  (8 comparisons)
Ternary search key 11  : not found  (8 comparisons)
n = 20: best case  binary = 1   ternary = 1
n = 20: worst case (absent key)  binary = 10   ternary = 12
```

### Q3.5 and Q3.6 Best and worst case

- **Best case:** the key is exactly at the first probe point (the middle for binary, the first third for ternary). Both need **1 comparison**, for every n.
- **Worst case (key absent):** I tried an absent key in **every one of the n + 1 gaps** (before the first element, between neighbours, after the last) and kept the largest count. This is exact, not a guess.

### Q3.7 Table, n = 10 to 100,000

| n | Best (binary) | Best (ternary) | Worst binary | Predicted 2(⌊log₂n⌋+1) | Worst ternary | Predicted 4⌈log₃(n+1)⌉ | Average binary | Average ternary |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1 | 1 | 8 | 8 | 12 | 12 | 7.1 | 7.8 |
| 100 | 1 | 1 | 14 | 14 | 20 | 20 | 13.5 | 14.6 |
| 1,000 | 1 | 1 | 20 | 20 | 28 | 28 | 20.0 | 21.8 |
| 10,000 | 1 | 1 | 28 | 28 | 36 | 36 | 26.7 | 28.7 |
| 100,000 | 1 | 1 | 34 | 34 | 44 | 44 | 33.4 | 35.7 |

The "Predicted" columns come from solving the recurrences below. They match the measured worst case **exactly in every row**. (The "average" columns are the average over all n + 1 absent-key gaps.)

### Explaining the result with the recurrences

**Binary search:** each round costs 2 comparisons and cuts the range to half.

T(n) = T(n/2) + 2  →  after log₂n rounds, T(n) ≈ **2·log₂ n**

**Ternary search:** each round costs 4 comparisons and cuts the range to a third.

T(n) = T(n/3) + 4  →  after log₃n rounds, T(n) ≈ **4·log₃ n**

Change the base: log₃ n = log₂ n / log₂ 3 = log₂ n / 1.585. So

T_ternary(n) ≈ 4 / 1.585 · log₂ n = **2.52 · log₂ n**

against 2 · log₂ n for binary search. Ternary search takes **about 26% more comparisons** (2.52 ÷ 2 = 1.26). The table agrees: at n = 100,000 it is 44 against 34 (×1.29).

**Why ternary search is not better, although it has fewer rounds:** it is true that ternary search has fewer rounds (log₃ n is smaller than log₂ n). But each round costs **twice as many comparisons** (4 against 2), and it only removes a little more of the array. The factor 4 / log₂3 = 2.52 is bigger than 2. Both algorithms are Θ(log n), so the difference is only a constant factor, and binary search has the smaller constant. In other words, extra splitting is not free. The same is true for a 4-way or 10-way search.

---

## Summary

| Question | Main result |
|---|---|
| Q1 | Strassen uses 7^k multiplications against n³ (60.7% fewer at n = 128). In pure Python it is slower in time, because of its many additions and copies. The fastest cutoff was **32**, and it is only about 6% faster than the traditional method at n = 128. |
| Q2 | Karatsuba grows ×3 per doubling against ×4 for grade-school, and was correct in 280/280 tests. It is faster in time from about **512 digits** (3.2× faster at 4096). |
| Q3 | Best case is 1 comparison for both. Worst case matches 2(⌊log₂n⌋+1) and 4⌈log₃(n+1)⌉ exactly. Ternary needs about 26% more comparisons than binary search. |
