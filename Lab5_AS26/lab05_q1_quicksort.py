"""Lab 05 - Q1: Quicksort variants (Lomuto, Hoare, randomised, three-way).

Every variant recurses on the smaller part and loops on the larger part,
so the recursion depth is at most about log2(n), even on sorted input.
Comparisons = number of comparisons between two array elements.
(Three-way counts every '<' or '>' test it makes, so it counts 1 or 2 per element.)
"""
import random
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIZES = [1000, 2000, 4000, 8000, 16000]
KINDS = ["random", "sorted", "reverse", "duplicates"]


def quicksort_lomuto(a):
    """Lomuto partition, last element as pivot. Returns comparison count."""
    cmp = 0

    def qs(lo, hi):
        nonlocal cmp
        while lo < hi:
            pivot = a[hi]
            i = lo
            for j in range(lo, hi):
                if a[j] < pivot:
                    a[i], a[j] = a[j], a[i]
                    i += 1
            cmp += hi - lo                       # one comparison per element
            a[i], a[hi] = a[hi], a[i]
            if i - lo < hi - i:                  # recurse on the smaller part
                qs(lo, i - 1); lo = i + 1
            else:
                qs(i + 1, hi); hi = i - 1

    qs(0, len(a) - 1)
    return cmp


def hoare_partition(a, lo, hi, pick):
    """Hoare partition. Returns (j, comparisons). Parts are [lo..j] and [j+1..hi]."""
    pivot = a[pick(lo, hi)]
    i, j, c = lo - 1, hi + 1, 0
    while True:
        i += 1
        c += 1
        while a[i] < pivot:
            i += 1
            c += 1
        j -= 1
        c += 1
        while a[j] > pivot:
            j -= 1
            c += 1
        if i >= j:
            return j, c
        a[i], a[j] = a[j], a[i]


def quicksort_hoare(a, pick=lambda lo, hi: (lo + hi) // 2):
    """Hoare partition, middle element as pivot (pick can be changed)."""
    cmp = 0

    def qs(lo, hi):
        nonlocal cmp
        while lo < hi:
            j, c = hoare_partition(a, lo, hi, pick)
            cmp += c
            if j - lo + 1 < hi - j:
                qs(lo, j); lo = j + 1
            else:
                qs(j + 1, hi); hi = j

    qs(0, len(a) - 1)
    return cmp


def quicksort_random(a, rng=random.Random(5)):
    """Randomised quicksort: random pivot, then Lomuto partition."""
    cmp = 0

    def qs(lo, hi):
        nonlocal cmp
        while lo < hi:
            r = rng.randint(lo, hi)
            a[r], a[hi] = a[hi], a[r]
            pivot = a[hi]
            i = lo
            for j in range(lo, hi):
                if a[j] < pivot:
                    a[i], a[j] = a[j], a[i]
                    i += 1
            cmp += hi - lo
            a[i], a[hi] = a[hi], a[i]
            if i - lo < hi - i:
                qs(lo, i - 1); lo = i + 1
            else:
                qs(i + 1, hi); hi = i - 1

    qs(0, len(a) - 1)
    return cmp


def quicksort_three_way(a):
    """Three-way (Dutch national flag) partition, middle element as pivot."""
    cmp = 0

    def qs(lo, hi):
        nonlocal cmp
        while lo < hi:
            pivot = a[(lo + hi) // 2]
            lt, i, gt = lo, lo, hi
            while i <= gt:
                x = a[i]
                cmp += 1
                if x < pivot:
                    a[lt], a[i] = a[i], a[lt]
                    lt += 1; i += 1
                else:
                    cmp += 1
                    if x > pivot:
                        a[i], a[gt] = a[gt], a[i]
                        gt -= 1
                    else:
                        i += 1
            # now a[lo..lt-1] < pivot, a[lt..gt] == pivot, a[gt+1..hi] > pivot
            if lt - lo < hi - gt:
                qs(lo, lt - 1); lo = gt + 1
            else:
                qs(gt + 1, hi); hi = lt - 1

    qs(0, len(a) - 1)
    return cmp


VARIANTS = {
    "Lomuto (last pivot)": quicksort_lomuto,
    "Hoare (middle pivot)": quicksort_hoare,
    "Randomised": quicksort_random,
    "Three-way": quicksort_three_way,
}


def make_input(kind, n, rng):
    if kind == "random":
        return [rng.randint(0, 10 ** 6) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    return [rng.randint(0, 9) for _ in range(n)]      # many duplicates


def self_test():
    rng = random.Random(1)
    for fn in VARIANTS.values():
        for kind in KINDS:
            for n in (0, 1, 2, 3, 10, 50, 300):
                a = make_input(kind, n, rng)
                b = a[:]
                fn(b)
                assert b == sorted(a), (fn.__name__, kind, n)
    print("Self-test passed: all 4 variants sort correctly on all 4 input types.")


def main():
    self_test()
    rng = random.Random(2026)
    comps, times = {}, {}
    for kind in KINDS:
        for n in SIZES:
            base = make_input(kind, n, rng)
            for name, fn in VARIANTS.items():
                a = base[:]
                t = time.perf_counter()
                c = fn(a)
                dt = time.perf_counter() - t
                assert a == sorted(base)
                comps[kind, n, name], times[kind, n, name] = c, dt
            print(f"  done {kind} n={n}", flush=True)

    for title, data, fmt in (("Comparisons", comps, lambda x: f"{x:,}"),
                             ("Time (seconds)", times, lambda x: f"{x:.4f}")):
        print(f"\n===== {title} =====")
        for kind in KINDS:
            print(f"\n{kind} input")
            print(f"{'n':>7}" + "".join(f"{v:>24}" for v in VARIANTS))
            for n in SIZES:
                print(f"{n:>7}" + "".join(f"{fmt(data[kind, n, v]):>24}" for v in VARIANTS))

    # Plot: top row comparisons, bottom row time
    fig, axes = plt.subplots(2, 4, figsize=(16, 7))
    for col, kind in enumerate(KINDS):
        for name in VARIANTS:
            axes[0][col].plot(SIZES, [comps[kind, n, name] for n in SIZES], "o-", label=name)
            axes[1][col].plot(SIZES, [times[kind, n, name] for n in SIZES], "o-", label=name)
        axes[0][col].set_title(f"{kind} input")
        for row in (0, 1):
            axes[row][col].set_xscale("log"); axes[row][col].set_yscale("log")
            axes[row][col].grid(True, which="both", alpha=0.3)
        axes[1][col].set_xlabel("n")
    axes[0][0].set_ylabel("Comparisons"); axes[1][0].set_ylabel("Time (s)")
    axes[0][0].legend(fontsize=8)
    fig.suptitle("Q1: Quicksort variants (log-log scale)")
    plt.tight_layout(); plt.savefig("lab5_q1_plot.png", dpi=130)
    print("\nSaved plot to lab5_q1_plot.png")

    # Extra check for the report: Hoare with the FIRST element as pivot
    print("\nExtra: Hoare with first element as pivot, n = 2000 (comparisons)")
    for kind in KINDS:
        a = make_input(kind, 2000, random.Random(3))
        print(f"  {kind:>10}: {quicksort_hoare(a, pick=lambda lo, hi: lo):,}")


if __name__ == "__main__":
    main()
