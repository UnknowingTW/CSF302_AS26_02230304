"""Lab 06 - Q1: Rod cutting (naive recursion, top-down memoisation, bottom-up DP)."""
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_PRICES = [0, 1, 5, 8, 9, 10, 17, 17, 20, 24, 30]      # p[0] = 0, p[1..10]


def price_table(n):
    """Prices for lengths 0..n. For lengths above 10 use p[i] = 3 * i."""
    p = BASE_PRICES[:]
    for i in range(11, n + 1):
        p.append(3 * i)
    return p


def cut_rod_naive(p, n, counter):
    """Plain recursion. counter[0] counts every call. Time O(2^n)."""
    counter[0] += 1
    if n == 0:
        return 0
    best = float("-inf")
    for i in range(1, n + 1):
        best = max(best, p[i] + cut_rod_naive(p, n - i, counter))
    return best


def cut_rod_memo(p, n):
    """Top-down with a memo table. Returns (revenue, pieces, calls). Time O(n^2)."""
    r = [None] * (n + 1)
    s = [0] * (n + 1)
    calls = [0]

    def solve(j):
        calls[0] += 1
        if r[j] is not None:                 # already solved: just look it up
            return r[j]
        if j == 0:
            r[0] = 0
            return 0
        best = float("-inf")
        for i in range(1, j + 1):
            v = p[i] + solve(j - i)
            if v > best:
                best, s[j] = v, i
        r[j] = best
        return best

    revenue = solve(n)
    return revenue, pieces_from(s, n), calls[0]


def cut_rod_bottom_up(p, n):
    """Bottom-up table. Returns (revenue, pieces, inner_loop_steps). Time O(n^2)."""
    r = [0] * (n + 1)
    s = [0] * (n + 1)
    steps = 0
    for j in range(1, n + 1):
        best = float("-inf")
        for i in range(1, j + 1):
            steps += 1
            if p[i] + r[j - i] > best:
                best, s[j] = p[i] + r[j - i], i
        r[j] = best
    return r[n], pieces_from(s, n), steps


def pieces_from(s, n):
    out = []
    while n > 0:
        out.append(s[n])
        n -= s[n]
    return out


def avg_time(fn, *args, loops):
    t = time.perf_counter()
    for _ in range(loops):
        fn(*args)
    return (time.perf_counter() - t) / loops


def main():
    p = price_table(10)
    print("Prices for lengths 1..10:", p[1:])
    print(f"\n{'n':>3} {'max revenue':>12}  pieces (bottom-up)")
    for n in range(1, 11):
        a = cut_rod_naive(p, n, [0])
        b, pieces_b, _ = cut_rod_memo(p, n)
        c, pieces_c, _ = cut_rod_bottom_up(p, n)
        assert a == b == c
        print(f"{n:>3} {c:>12}  {pieces_c}")

    print("\nCalls and time (prices beyond 10 use p[i] = 3i)")
    print(f"{'n':>3} | {'naive calls':>12} {'naive (s)':>10} | {'memo calls':>10} {'memo (s)':>10} "
          f"| {'table steps':>11} {'bottom-up (s)':>14}")
    rows = []
    for n in (5, 10, 15, 20, 25):
        p = price_table(n)
        c = [0]
        t = time.perf_counter()
        r1 = cut_rod_naive(p, n, c)
        t_naive = time.perf_counter() - t
        t_memo = avg_time(cut_rod_memo, p, n, loops=2000)
        t_bu = avg_time(cut_rod_bottom_up, p, n, loops=2000)
        r2, _, calls_memo = cut_rod_memo(p, n)
        r3, _, steps = cut_rod_bottom_up(p, n)
        assert r1 == r2 == r3
        rows.append((n, c[0], t_naive, calls_memo, t_memo, steps, t_bu))
        print(f"{n:>3} | {c[0]:>12,} {t_naive:>10.5f} | {calls_memo:>10} {t_memo:>10.7f} "
              f"| {steps:>11} {t_bu:>14.7f}  (revenue {r1})", flush=True)

    ns = [r[0] for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
    ax[0].plot(ns, [r[1] for r in rows], "o-", label="Naive (2^n calls)")
    ax[0].plot(ns, [r[3] for r in rows], "s-", label="Memoised (1 + n(n+1)/2 calls)")
    ax[0].plot(ns, [r[5] for r in rows], "^--", label="Bottom-up (n(n+1)/2 steps)")
    ax[0].set_yscale("log"); ax[0].set_xlabel("n"); ax[0].set_ylabel("Calls / steps")
    ax[0].set_title("Q1: Number of calls")
    ax[1].plot(ns, [r[2] for r in rows], "o-", label="Naive")
    ax[1].plot(ns, [r[4] for r in rows], "s-", label="Memoised")
    ax[1].plot(ns, [r[6] for r in rows], "^--", label="Bottom-up")
    ax[1].set_yscale("log"); ax[1].set_xlabel("n"); ax[1].set_ylabel("Time (s)")
    ax[1].set_title("Q1: Execution time")
    for a in ax:
        a.grid(True, which="both", alpha=0.3); a.legend()
    plt.tight_layout(); plt.savefig("lab6_q1_plot.png", dpi=140)
    print("Saved plot to lab6_q1_plot.png")


if __name__ == "__main__":
    main()
