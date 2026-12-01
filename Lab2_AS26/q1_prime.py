"""Lab 02 - Q1: Prime number testing (naive vs optimised) with step counts."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DEFAULT = [2, 29, 97, 1009, 7919, 65537, 999999, 1000001, 1000003,
           10000019, 100000007, 100140049]


def naive_is_prime(n):
    """Check divisibility from 2 to n-1. Returns (is_prime, divisions)."""
    if n < 2:
        return False, 0
    steps = 0
    for d in range(2, n):
        steps += 1
        if n % d == 0:
            return False, steps
    return True, steps


def optimised_is_prime(n):
    """Check divisibility from 2 up to sqrt(n). Returns (is_prime, divisions)."""
    if n < 2:
        return False, 0
    steps = 0
    for d in range(2, math.isqrt(n) + 1):
        steps += 1
        if n % d == 0:
            return False, steps
    return True, steps


def sieve(n):
    """Sieve of Eratosthenes. Returns (list_of_primes, marking_steps)."""
    flags = [True] * (n + 1)
    flags[0:2] = [False, False]
    steps = 0
    for i in range(2, math.isqrt(n) + 1):
        if flags[i]:
            for j in range(i * i, n + 1, i):
                flags[j] = False
                steps += 1
    return [i for i, f in enumerate(flags) if f], steps


def main():
    text = input("Enter at least 10 numbers separated by spaces (blank = default list): ").strip()
    nums = [int(x) for x in text.split()] if text else DEFAULT
    if len(nums) < 10:
        print("Need at least 10 numbers, using the default list instead.")
        nums = DEFAULT

    rows = []
    print(f"\n{'n':>12} | {'naive':>8} {'steps':>11} | {'optimised':>9} {'steps':>8}")
    print("-" * 60)
    for n in nums:
        a, sa = naive_is_prime(n)
        b, sb = optimised_is_prime(n)
        assert a == b
        rows.append((n, a, sa, sb))
        print(f"{n:>12} | {'prime' if a else 'composite':>8} {sa:>11} | {'prime' if b else 'composite':>9} {sb:>8}")

    # plot (primes joined by lines, composites shown as separate markers)
    rows.sort()
    pr = [r for r in rows if r[1] and r[2] > 0]      # primes (n=2 has 0 steps, skipped on log axis)
    co = [r for r in rows if not r[1]]
    plt.figure(figsize=(7, 4.5))
    plt.plot([r[0] for r in pr], [r[2] for r in pr], "o-", color="tab:blue", label="Naive, prime n")
    plt.plot([r[0] for r in pr], [r[3] for r in pr], "s-", color="tab:orange", label="Optimised, prime n")
    plt.plot([r[0] for r in co], [r[2] for r in co], "x", color="tab:blue", ms=9, label="Naive, composite n")
    plt.plot([r[0] for r in co], [r[3] for r in co], "+", color="tab:orange", ms=10, label="Optimised, composite n")
    plt.xscale("log"); plt.yscale("log")
    plt.xlabel("n"); plt.ylabel("Number of divisions (steps)")
    plt.title("Q1: Step count vs n (log-log scale)")
    plt.grid(True, which="both", alpha=0.3); plt.legend()
    plt.tight_layout(); plt.savefig("q1_plot.png", dpi=150)
    print("\nSaved plot to q1_plot.png")

    # optional: sieve
    primes, s = sieve(100)
    print("\nPrimes up to 100 (sieve):", primes)
    big, s2 = sieve(1000003)
    print(f"Sieve up to 1000003: {len(big)} primes found, {s2} marking steps")


if __name__ == "__main__":
    main()
