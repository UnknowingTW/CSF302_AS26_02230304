"""Part C - timing experiments.  Writes results.json and figures/*.png."""

import json
import os
import random
import statistics
import sys
import threading
import time

import sorts

SIZES = [1000 * 2 ** k for k in range(7)]          # 1,000 .. 64,000
REPEATS = 3
OUT = {}


def make_input(kind, n, seed=0):
    rng = random.Random(seed + n)
    if kind == "random":
        return [rng.randint(0, 10 ** 6) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "dups":
        return [rng.randint(0, 9) for _ in range(n)]
    raise ValueError(kind)


def time_once(fn, data):
    a = list(data)
    t0 = time.perf_counter()
    fn(a)
    t = time.perf_counter() - t0
    assert a == sorted(data)
    return t


def time_best(fn, data, repeats=REPEATS):
    """Min of `repeats` runs; returns ('ok', secs) or ('RecursionError', None)."""
    times = []
    for _ in range(repeats):
        try:
            times.append(time_once(fn, data))
        except RecursionError:
            return "RecursionError", None
        if times[-1] > 5:          # slow case: one run is enough
            break
    return "ok", min(times)


# 1. Main table: default recursion limit (1000), as the bank would run it ----
print("recursion limit:", sys.getrecursionlimit())
main = {}
for algo, fn in [("basic", sorts.quicksort_basic),
                 ("improved", lambda a: sorts.quicksort_improved(a, 16, seed=1)),
                 ("sorted()", lambda a: a.__setitem__(slice(None), sorted(a)))]:
    for kind in ["random", "sorted", "dups"]:
        for n in SIZES:
            status, t = time_best(fn, make_input(kind, n))
            main[f"{algo}|{kind}|{n}"] = [status, t]
            print(f"{algo:9s} {kind:7s} {n:6d} {status:15s} {t}")
OUT["main"] = main


# 2. Basic quicksort with the recursion limit removed (big thread stack) -----
def run_unlimited(results):
    sys.setrecursionlimit(1_000_000)
    for kind in ["sorted", "dups"]:
        prev = None
        for n in SIZES:
            if prev and prev * 4 > 90:      # quadratic: next one ~4x slower
                results[f"{kind}|{n}"] = ["skipped", prev * 4]
                prev *= 4
                continue
            status, t = time_best(sorts.quicksort_basic, make_input(kind, n), 1)
            results[f"{kind}|{n}"] = [status, t]
            prev = t
            print("unlimited basic", kind, n, t, flush=True)
    sys.setrecursionlimit(1000)

threading.stack_size(512 * 1024 * 1024)
unl = {}
th = threading.Thread(target=run_unlimited, args=(unl,))
th.start(); th.join()
OUT["basic_unlimited"] = unl


# 3. Ablation: random pivot but 2-way Lomuto, on duplicates -----------------
abl = {}
prev = None
for n in SIZES:
    if prev and prev * 4 > 60:
        abl[str(n)] = ["skipped", prev * 4]; prev *= 4; continue
    status, t = time_best(lambda a: sorts.quicksort_random_lomuto(a, 16, 1),
                          make_input("dups", n), 1)
    abl[str(n)] = [status, t]; prev = t
    print("random-lomuto dups", n, t, flush=True)
OUT["ablation_random_lomuto_dups"] = abl


# 4. Cutoff experiment, n = 100,000 random ----------------------------------
N = 100_000
data = make_input("random", N, seed=99)
cut = {}
for r in range(15):                       # interleave cutoffs to cancel drift
    for c in [1, 4, 8, 16, 32, 64]:
        cut.setdefault(str(c), []).append(
            time_once(lambda a: sorts.quicksort_improved(a, c, seed=r), data))
for c in [1, 4, 8, 16, 32, 64]:
    ts = cut[str(c)]
    cut[str(c)] = {"median": statistics.median(ts), "min": min(ts), "all": ts}
    print("cutoff", c, statistics.median(ts), flush=True)
OUT["cutoff"] = cut
best_c = min(cut, key=lambda c: cut[c]["median"])
OUT["best_cutoff"] = int(best_c)


# 5. Best version vs sorted(), n = 100,000 ----------------------------------
cmp = {}
for kind in ["random", "sorted", "dups"]:
    d = make_input(kind, N, seed=7)
    tq = statistics.median(time_once(
        lambda a: sorts.quicksort_improved(a, int(best_c), seed=3), d) for _ in range(5))
    ts = statistics.median(time_once(lambda a: a.__setitem__(slice(None), sorted(a)), d) for _ in range(5))
    cmp[kind] = {"improved": tq, "sorted": ts, "ratio": tq / ts}
    print("vs sorted", kind, tq, ts, tq / ts, flush=True)
OUT["vs_sorted"] = cmp


# 6. Algorithm vs language: count comparisons -------------------------------
class C:
    __slots__ = ("v",)
    count = 0
    def __init__(self, v): self.v = v
    def __lt__(self, o): C.count += 1; return self.v < o.v
    def __gt__(self, o): C.count += 1; return self.v > o.v
    def __le__(self, o): C.count += 1; return self.v <= o.v

cc = {}
for kind in ["random", "sorted", "dups"]:
    d = make_input(kind, N, seed=7)
    C.count = 0; a = [C(x) for x in d]
    sorts.quicksort_improved(a, int(best_c), seed=3); q = C.count
    C.count = 0; b = sorted(C(x) for x in d); s = C.count
    cc[kind] = {"improved": q, "sorted": s}
    print("comparisons", kind, q, s, flush=True)
OUT["comparisons"] = cc

# per-comparison cost in pure Python vs C, to separate language overhead
d = make_input("random", N, seed=7)
OUT["n_log2_n"] = N * __import__("math").log2(N)

with open("results.json", "w") as f:
    json.dump(OUT, f, indent=1)
print("done")
