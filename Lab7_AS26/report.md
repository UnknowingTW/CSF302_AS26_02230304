# Lab 7: Greedy and Randomized Algorithms

**Module:** CSF302, Unit 7
**Files:** `q1_greedy.py`, `q2_huffman.py`, `q3_graphs.py`, `q4_random.py`, `data/`, `out_q1.txt` … `out_q4.txt`
**Setup:** Python 3.13, one shared cloud machine. Every number below was printed by the programs (see the `out_q*.txt` files). Run each program with `python q1_greedy.py`, and so on.

---

## Q1. Activity Selection and Knapsack

### 1.1 Earliest finish time

Sort the activities by finish time. Take an activity if it starts at or after the finish of the last one taken. File `data/activities.txt` has 11 `(start, finish)` pairs.

```
earliest finish picks: [(1, 4), (5, 7), (8, 11), (12, 16)]      -> 4 activities
```

### 1.2 Two other greedy rules

I wrote `earliest_start` and `shortest` with the same code and only a different sort key. Then I tested random inputs (3 to 6 activities, times 0 to 12) and kept the smallest input where the rule picks fewer activities than earliest finish.

| Rule | Counterexample | Rule picks | Earliest finish picks |
|---|---|---|---|
| Earliest start | `(3,12) (5,7) (11,12)` | 1 activity: `(3,12)` | 2 activities: `(5,7) (11,12)` |
| Shortest duration | `(7,10) (10,11) (10,11)` | 1 activity: `(10,11)` | 2 activities: `(7,10) (10,11)` |

*Why they fail:*
- **Earliest start** picks a long activity that starts first and blocks everything else.
- **Shortest duration** picks a short activity in the middle that blocks two longer ones. A cleaner example is `(1,5) (4,6) (5,9)`: the shortest one, `(4,6)`, overlaps both others, so the rule gets 1, but `(1,5) (5,9)` gives 2.

As a check, on 20,000 other random inputs, earliest finish was **never** beaten by the other two rules. This agrees with the proof that earliest finish is optimal: the activity that finishes first leaves the most room for the rest.

### 1.3 Fractional knapsack

Sort by value/weight, highest first. Take whole items while they fit, then take a fraction of the next one.

Items (value, weight) = (60,10), (100,20), (120,30), capacity 50:
take items 1 and 2 in full and **2/3 of item 3** → total value **240.0**.

### 1.4 The same rule on 0/1 knapsack

Here an item is taken only if it fits completely. I compared it with a DP solution on **200,000 random inputs** (2 to 6 items).

**Worst ratio (greedy ÷ optimal) found = 0.059.**
The input was items `(value, weight) = (1,1), (17,23)` with capacity 23. Greedy takes the small item first (ratio 1.0 against 0.74), and then the big item no longer fits. Greedy gets 1, the best is 17.

This can be made as bad as we like. With items `(2,1)` and `(2W−1, W)` and capacity W, greedy always gets 2 but the optimal value is 2W − 1:

| capacity W | greedy | optimal | ratio |
|---:|---:|---:|---:|
| 10 | 2 | 19 | 0.105 |
| 100 | 2 | 199 | 0.010 |
| 1000 | 2 | 1999 | 0.001 |

So there is **no fixed bound**: greedy for 0/1 knapsack can be arbitrarily bad. It works for the fractional version because we can always fill the last gap with a piece of an item.

---

## Q2. Huffman Coding

`q2_huffman.py` counts the characters, puts them in a `heapq` priority queue, and repeatedly joins the two lowest-frequency nodes. Codes are read from the tree (left = `0`, right = `1`). A counter is used as a tie-breaker so that `heapq` never has to compare two nodes.

### 2.2 Code tables

The full table is printed by the program. Here is a small one that is easy to check by hand, `abracadabra`:

| char | freq | code |
|---|---:|---|
| a | 5 | `0` |
| b | 2 | `110` |
| c | 1 | `100` |
| d | 1 | `101` |
| r | 2 | `111` |

The most frequent letter gets the shortest code. Total = 23 bits against 88 bits for 8-bit encoding.

For the real files, the shortest codes are (full table in `out_q2.txt`):
- `english_license.txt`: space `111` (3 bits), `e` `000` (3 bits), then `a i n o r t` with 4 bits.
- `python_code.txt`: space `11` (2 bits), then `a e n s t` with 4 bits.
- `transactions.txt`: `0` → `1`, newline → `00`, `1` → `011`, `2` → `0100`, `5` → `0101`.

### 2.3 Encode and decode

Each file was turned into a string of `0`/`1` characters and decoded by walking the tree. **The decoded text equalled the original for all four files.**

### 2.4 Compression ratio

Ratio = Huffman bits ÷ (8 × number of characters). Smaller is better.

| File | Characters | Distinct | 8-bit size (bits) | Huffman size (bits) | **Ratio** | Avg bits/char |
|---|---:|---:|---:|---:|---:|---:|
| `english_license.txt` (GPL-3 text) | 35,149 | 76 | 281,192 | 162,016 | **0.576** | 4.61 |
| `python_code.txt` (a Python source file) | 102,948 | 90 | 823,584 | 442,521 | **0.537** | 4.30 |
| `transactions.txt` (20,000 bank-style amounts) | 80,035 | 5 | 640,280 | 148,947 | **0.233** | 1.86 |
| `tiny.txt` (`abracadabra`) | 11 | 5 | 88 | 23 | 0.261 | 2.09 |

**What I notice:**
- English text and code save about **42–46%**. The bank-style data saves **77%**, because only 5 symbols occur and one of them (`0`) is very common.
- The average length is always within **0.04 bits** of the entropy (the theoretical minimum for coding each character on its own: 4.57, 4.26, 1.83). Huffman is very close to the best possible here.
- These sizes do **not** include the code table that must be stored with the file. For a 35 KB file this is small (about 76 symbols), but for a tiny file like `abracadabra` it would remove the saving.

---

## Q3. Shortest Paths and Minimum Spanning Trees

### 3.1 Dijkstra with a binary heap

`read_graph` reads `V E` and then `u v w` lines (directed). Result for `data/graph.txt`, source 0:

| To | Distance | Path |
|---:|---:|---|
| 0 | 0 | 0 |
| 1 | 7 | 0 → 1 |
| 2 | 9 | 0 → 2 |
| 3 | 20 | 0 → 2 → 3 |
| 4 | 20 | 0 → 2 → 5 → 4 |
| 5 | 11 | 0 → 2 → 5 |

The answers match Bellman–Ford on this graph and on **500 / 500** random graphs with non-negative weights.

### 3.2 and 3.3 Kruskal and Prim

- **Kruskal:** sort the edges, add an edge if union-find says its ends are in different trees.
- **Prim:** grow one tree from vertex 0, using a heap to find the cheapest edge leaving the tree.

On **300 random connected graphs** (2 to 60 vertices), Kruskal and Prim gave the **same total weight every time (300 / 300)**.

### 3.4 Timing, V = 1,000 (milliseconds, best of 5)

| Graph | E | Kruskal | Prim (heap) | Prim (array, extra) |
|---|---:|---:|---:|---:|
| Sparse (E ≈ 3V) | 3,000 | **1.06** | 1.34 | 25.37 |
| Dense (E ≈ V²/4) | 250,000 | **49.30** | 563.33 | 80.61 |

**Which wins?**
In my Python code **Kruskal wins on both graphs**. On the sparse graph the two are close (1.06 and 1.34 ms). On the dense graph Kruskal is about **11 times faster** than Prim with a heap.

This is not what the theory says. In theory Prim with a heap costs O(E log V) and Kruskal costs O(E log E) = O(E log V), which is the same, and Prim is the one that is usually recommended for dense graphs. I think there are two reasons:

1. **Kruskal does its sorting in C.** Python's `sorted()` is very fast. Sorting the 250,000 edges alone takes 47 ms, which is almost the whole Kruskal time. Kruskal also stops as soon as it has V − 1 = 999 edges, so union-find does little work.
2. **Heap Prim does a lot of Python work on a dense graph.** It can push up to 2E = 500,000 entries into the heap, and each `heappush` and `heappop` is a call from Python.

I tested the first idea by also writing Prim **without a heap** (scan an array for the cheapest vertex, O(V² + E)). That is the version meant for dense graphs, and it is **7 times faster than heap Prim** on the dense graph (80.6 against 563.3 ms). On the sparse graph the array version is much worse (25.4 ms), because the V² scan does not depend on how few edges there are. So the theory holds *inside* the Prim family: **heap for sparse, array for dense**. The surprise is only that Python's built-in sort makes Kruskal the best choice overall in this setting. The speed ranking would probably be different in C or Java.

### 3.5 Dijkstra with a negative edge

Graph (u, v, w): `0→1 (1)`, `1→2 (1)`, `0→3 (2)`, `3→1 (−5)`. Source 0.

| Vertex | Dijkstra | Correct (Bellman–Ford) |
|---:|---:|---:|
| 0 | 0 | 0 |
| 1 | **1** | **−3** (0→3→1 = 2 − 5) |
| 2 | **2** | **−2** |
| 3 | 2 | 2 |

Dijkstra takes vertex 1 with distance 1 (the smallest in the heap) and marks it final. Then it reaches vertex 3 and finds the cheaper way 0→3→1 = −3, but vertex 1 is already "done" and is never updated. The error also spreads to vertex 2. Dijkstra's proof assumes that a longer path can never become shorter later, and a negative edge breaks that.

---

## Q4. Randomized Algorithms

### 4.1 Randomized quickselect

Pick a random pivot, partition into `<`, `=`, `>` (three-way, so duplicates are fine), and continue only in the part that contains position k. Expected time is O(n). It was correct on 2,000 / 2,000 random small tests with duplicates. Median of n random values, best of 3 runs, in ms:

| n | quickselect | `sorted(a)[k]` | quickselect ÷ sorted |
|---:|---:|---:|---:|
| 10,000 | 3.73 | 1.35 | 2.77 |
| 100,000 | 15.30 | 13.73 | 1.11 |
| 1,000,000 | 137.23 | 193.69 | **0.71** |

**Reading the result:** quickselect needs fewer steps (O(n) against O(n log n)), but the built-in `sorted()` is written in C. So quickselect only wins when n is large: it is slower at 10⁴, equal at 10⁵ and about **30% faster** at 10⁶. The ratio gets better as n grows, which is what the theory predicts.

For a fair comparison in the *same language*, I also compared it with my pure-Python `quicksort_improved` from Assignment 3. Quickselect is about **8 to 9 times faster** (1.5 against 12.2 ms at n = 10⁴, and 15.9 against 149.5 ms at n = 10⁵).

### 4.2 Miller–Rabin against trial division

I used 20 rounds with random bases for Miller–Rabin. Trial division tests odd divisors up to √n.

- **Agreement:** both gave the same answer for all **20 / 20** random 12-digit numbers. Also **no disagreement for every n < 20,000.**
- **But all 20 random numbers were composite.** (About 1 in 27 numbers of this size is prime.) Composite numbers usually stop early, so the timing is not a fair test: 0.034 ms for Miller–Rabin against 1.12 ms for trial division in total. One number (872580124477) took 1,106 µs with trial division and 9.6 µs with Miller–Rabin.
- **So I also tested 20 real 12-digit primes.** Miller–Rabin said "prime" for 20 / 20. Total time: **1.74 ms for Miller–Rabin against 203.8 ms for trial division, about 117 times faster.** For a prime, trial division must try about 500,000 divisors (√n / 2), while Miller–Rabin does 20 modular powers. For 30-digit or 100-digit numbers, trial division becomes impossible while Miller–Rabin stays fast.

### 4.3 Carmichael number 561

561 = 3 × 11 × 17 is composite, but it passes the simple Fermat test for every base that shares no factor with it. I ran **one** Miller–Rabin round with a random base, 1,000 times.

- It wrongly answered **"prime" 18 times out of 1,000 (1.8%).**
- Exact count: only **8 of the 558 possible bases are "strong liars"** (1.4%). So 1.8% is what we expect (the small difference is normal random variation).
- For comparison, the plain Fermat test is fooled by 318 of the 559 bases (57%). So the stronger Miller–Rabin condition catches Carmichael numbers much better.
- With k independent rounds, the chance of a wrong "prime" answer is at most about 0.014^k. After 3 rounds it is already about 3 in a million.

---

## Summary of main findings

| Question | Result |
|---|---|
| Q1 | Earliest finish is optimal. The other two rules fail on small examples. Greedy for 0/1 knapsack had a worst ratio of 0.059 and can be made as bad as we want. |
| Q2 | Decoding always restores the text. Compression ratio 0.54 to 0.58 for text and code, 0.23 for the repetitive bank data. |
| Q3 | Kruskal = Prim in total weight on 300/300 graphs. In Python, Kruskal was fastest on both graph types. Array-Prim beats heap-Prim on dense graphs. Dijkstra gives wrong answers with a negative edge. |
| Q4 | Quickselect beats sort-and-index only for large n (0.71× at 10⁶). Miller–Rabin agrees with trial division and is about 117 times faster on 12-digit primes. 561 fooled one round of Miller–Rabin 1.8% of the time. |
