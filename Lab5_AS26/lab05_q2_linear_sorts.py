"""Lab 05 - Q2: Counting sort and LSD radix sort, compared with merge sort."""
import random
import sys
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def counting_sort(a, k, key=None):
    """Stable counting sort for integer keys in 0..k. Time O(n + k)."""
    keys = a if key is None else [key(x) for x in a]
    count = [0] * (k + 1)
    for x in keys:
        count[x] += 1
    total = 0
    for v in range(k + 1):               # prefix sums: count[v] = start position of key v
        count[v], total = total, total + count[v]
    out = [None] * len(a)
    for idx, x in enumerate(a):          # go left to right, so equal keys keep their order
        kv = x if key is None else keys[idx]
        out[count[kv]] = x
        count[kv] += 1
    return out


def radix_sort(a, base=10):
    """LSD radix sort. Uses a stable counting sort on each digit. Time O(d (n + base))."""
    if not a:
        return []
    biggest = max(a)
    out, exp = a, 1
    while biggest // exp > 0:
        out = counting_sort(out, base - 1, key=lambda x, e=exp: (x // e) % base)
        exp *= base
    return out


def merge_sort(a):
    """Plain top-down merge sort (used as the comparison sort)."""
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    nl, nr = len(left), len(right)
    while i < nl and j < nr:
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def timed(fn, *args, **kw):
    t = time.perf_counter()
    r = fn(*args, **kw)
    return r, time.perf_counter() - t


def self_test():
    rng = random.Random(1)
    for _ in range(300):
        n, k = rng.randint(0, 60), rng.choice([1, 5, 100, 10 ** 5])
        a = [rng.randint(0, k) for _ in range(n)]
        assert counting_sort(a, k) == sorted(a)
        assert radix_sort(a, 10) == sorted(a)
        assert radix_sort(a, 256) == sorted(a)
        assert merge_sort(a) == sorted(a)
    print("Self-test passed (counting, radix base 10, radix base 256, merge sort).")


def stability_demo():
    rng = random.Random(8)
    pairs = [(rng.randint(0, 3), i) for i in range(14)]        # (key, original index)
    out = counting_sort(pairs, 3, key=lambda p: p[0])
    print("\nStability demo: sorting (key, original index) pairs by key only")
    print("  input :", pairs)
    print("  output:", out)
    stable = all(not (x[0] == y[0] and x[1] > y[1]) for x, y in zip(out, out[1:]))
    print("  equal keys keep their original order (index goes up inside each key):", stable)
    big = [(rng.randint(0, 50), i) for i in range(100000)]
    out = counting_sort(big, 50, key=lambda p: p[0])
    ok = all(x[0] < y[0] or (x[0] == y[0] and x[1] < y[1]) for x, y in zip(out, out[1:]))
    print("  same check on 100,000 pairs with keys 0..50:", ok)
    # a non-stable version for contrast: fill positions from the right with the left-to-right order
    return stable and ok


def main(quick=False):
    self_test()
    stability_demo()
    rng = random.Random(2026)

    # Part 1: counting sort, n fixed, k varies
    n = 20000 if quick else 100000
    print(f"\nCounting sort vs merge sort, n = {n:,}, keys in 0..k")
    print(f"{'k':>12} {'counting (s)':>14} {'merge (s)':>11}")
    ks = [10, 10 ** 3, 10 ** 5, 10 ** 7]
    cs_t, ms_t = [], []
    for k in ks:
        a = [rng.randint(0, k) for _ in range(n)]
        r1, t1 = timed(counting_sort, a, k)
        r2, t2 = timed(merge_sort, a)
        assert r1 == r2 == sorted(a)
        cs_t.append(t1); ms_t.append(t2)
        print(f"{k:>12,} {t1:>14.4f} {t2:>11.4f}", flush=True)

    # Part 2: radix sort, k = 10^9 fixed, n varies
    ns = [10_000, 20_000, 50_000, 100_000, 200_000, 500_000, 1_000_000]
    if quick:
        ns = ns[:4]
    K = 10 ** 9
    print(f"\nRadix sort vs merge sort, keys in 0..{K:,}")
    print(f"{'n':>10} {'radix-10 (s)':>13} {'radix-256 (s)':>14} {'merge (s)':>11}")
    r10, r256, mg = [], [], []
    for n2 in ns:
        a = [rng.randint(0, K) for _ in range(n2)]
        x1, t1 = timed(radix_sort, a, 10)
        x2, t2 = timed(radix_sort, a, 256)
        x3, t3 = timed(merge_sort, a)
        assert x1 == x2 == x3 == sorted(a)
        r10.append(t1); r256.append(t2); mg.append(t3)
        print(f"{n2:>10,} {t1:>13.3f} {t2:>14.3f} {t3:>11.3f}", flush=True)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    ax[0].plot(ks, cs_t, "o-", label="Counting sort")
    ax[0].plot(ks, ms_t, "s--", label="Merge sort")
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    ax[0].set_xlabel("k (largest key)"); ax[0].set_ylabel("Time (s)")
    ax[0].set_title(f"Counting sort, n = {n:,}")
    ax[1].plot(ns, r10, "o-", label="Radix sort (base 10)")
    ax[1].plot(ns, r256, "^-", label="Radix sort (base 256)")
    ax[1].plot(ns, mg, "s--", label="Merge sort")
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_xlabel("n"); ax[1].set_ylabel("Time (s)")
    ax[1].set_title("Radix sort, k = 10^9")
    for a_ in ax:
        a_.grid(True, which="both", alpha=0.3); a_.legend()
    plt.tight_layout(); plt.savefig("lab5_q2_plot.png", dpi=140)
    print("Saved plot to lab5_q2_plot.png")


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
