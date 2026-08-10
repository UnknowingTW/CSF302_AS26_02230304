
import time
import csv
import math
import matplotlib.pyplot as plt

INPUT_SIZES = [10_000, 50_000, 100_000, 500_000, 1_000_000]
NAIVE_MAX_N = 100_000  # naive trial division only runs up to this size


def is_prime_naive(k):
    if k < 2:
        return False
    for i in range(2, k):
        if k % i == 0:
            return False
    return True


def naive_trial_division(n):
    return [k for k in range(2, n + 1) if is_prime_naive(k)]


def is_prime_optimized(k):
    if k < 2:
        return False
    if k in (2, 3):
        return True
    if k % 2 == 0:
        return False
    for i in range(3, int(math.isqrt(k)) + 1, 2):
        if k % i == 0:
            return False
    return True


def optimized_trial_division(n):
    return [k for k in range(2, n + 1) if is_prime_optimized(k)]


def sieve_of_eratosthenes(n):
    if n < 2:
        return []
    is_prime = [True] * (n + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(math.isqrt(n)) + 1):
        if is_prime[i]:
            for multiple in range(i * i, n + 1, i):
                is_prime[multiple] = False
    return [k for k, prime in enumerate(is_prime) if prime]


def time_fn(fn, n):
    start = time.perf_counter()
    result = fn(n)
    end = time.perf_counter()
    return end - start, len(result)


def run_benchmark():
    results = []  # (n, naive_time_or_None, optimized_time, sieve_time)

    for n in INPUT_SIZES:
        print(f"\n--- N = {n:,} ---")

        if n <= NAIVE_MAX_N:
            naive_time, naive_count = time_fn(naive_trial_division, n)
            print(f"  naive trial division: {naive_time:.4f}s ({naive_count} primes)")
        else:
            naive_time = None
            print(f"  naive trial division: skipped (N > {NAIVE_MAX_N:,}, too slow)")

        opt_time, opt_count = time_fn(optimized_trial_division, n)
        print(f"  optimized trial division: {opt_time:.4f}s ({opt_count} primes)")

        sieve_time, sieve_count = time_fn(sieve_of_eratosthenes, n)
        print(f"  sieve of eratosthenes: {sieve_time:.4f}s ({sieve_count} primes)")

        results.append((n, naive_time, opt_time, sieve_time))

    return results


def save_csv(results, path="q3_results.csv"):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "naive_trial_division_sec", "optimized_trial_division_sec", "sieve_of_eratosthenes_sec"])
        for row in results:
            n, naive, opt, sieve = row
            writer.writerow([n, "" if naive is None else naive, opt, sieve])
    print(f"\nSaved results to {path}")


def plot_results(results, path="q3_plot.png"):
    ns = [r[0] for r in results]
    naive = [r[1] for r in results]
    opt = [r[2] for r in results]
    sieve = [r[3] for r in results]

    naive_ns = [n for n, v in zip(ns, naive) if v is not None]
    naive_vals = [v for v in naive if v is not None]

    plt.figure(figsize=(9, 6))
    if naive_vals:
        plt.plot(naive_ns, naive_vals, marker="o", label="Naive Trial Division (O(n^2))")
    plt.plot(ns, opt, marker="o", label="Optimized Trial Division (O(n*sqrt(n)))")
    plt.plot(ns, sieve, marker="o", label="Sieve of Eratosthenes (O(n log log n))")
    plt.xlabel("N (generate primes up to N)")
    plt.ylabel("Time (seconds)")
    plt.title("Prime Generation Methods - Empirical Performance")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    print(f"Saved plot to {path}")

    plt.figure(figsize=(9, 6))
    if naive_vals:
        plt.plot(naive_ns, naive_vals, marker="o", label="Naive Trial Division (O(n^2))")
    plt.plot(ns, opt, marker="o", label="Optimized Trial Division (O(n*sqrt(n)))")
    plt.plot(ns, sieve, marker="o", label="Sieve of Eratosthenes (O(n log log n))")
    plt.xlabel("N (generate primes up to N)")
    plt.ylabel("Time (seconds, log scale)")
    plt.yscale("log")
    plt.title("Prime Generation Methods (log scale)")
    plt.legend()
    plt.grid(True, alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(path.replace(".png", "_logscale.png"), dpi=150)
    print(f"Saved log-scale plot to {path.replace('.png', '_logscale.png')}")


if __name__ == "__main__":
    results = run_benchmark()
    save_csv(results)
    plot_results(results)
