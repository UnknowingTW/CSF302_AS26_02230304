
import random
import time
import csv
import matplotlib.pyplot as plt

INPUT_SIZES = [1_000, 5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000]
TRIALS = 5          # number of repeated timing trials per input size
SEARCHES_PER_TRIAL = 50  # number of random target lookups averaged per trial


def linear_search(arr, target):
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1


def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def time_search(search_fn, data, targets):
    start = time.perf_counter()
    for t in targets:
        search_fn(data, t)
    end = time.perf_counter()
    return (end - start) / len(targets)  # average time per single search


def run_benchmark():
    results = []

    for n in INPUT_SIZES:
        print(f"\n--- n = {n:,} ---")
        linear_times = []
        binary_times = []

        for trial in range(TRIALS):
            data = [random.randint(0, n * 10) for _ in range(n)]
            sorted_data = sorted(data)

            # Mix of present and absent targets, drawn once per trial.
            targets = [random.choice(data) for _ in range(SEARCHES_PER_TRIAL // 2)]
            targets += [random.randint(-1, n * 10 + 1) for _ in range(SEARCHES_PER_TRIAL // 2)]

            lt = time_search(linear_search, data, targets)
            bt = time_search(binary_search, sorted_data, targets)

            linear_times.append(lt)
            binary_times.append(bt)

            print(f"  trial {trial + 1}: linear={lt*1e6:.3f} us  binary={bt*1e6:.3f} us")

        avg_linear = sum(linear_times) / TRIALS
        avg_binary = sum(binary_times) / TRIALS
        results.append((n, avg_linear, avg_binary))
        print(f"  avg: linear={avg_linear*1e6:.3f} us  binary={avg_binary*1e6:.3f} us")

    return results
ti

def save_csv(results, path="q1_results.csv"):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "avg_linear_search_time_sec", "avg_binary_search_time_sec"])
        writer.writerows(results)
    print(f"\nSaved results to {path}")


def plot_results(results, path="q1_plot.png"):
    ns = [r[0] for r in results]
    linear = [r[1] * 1e6 for r in results]  # microseconds
    binary = [r[2] * 1e6 for r in results]

    plt.figure(figsize=(9, 6))
    plt.plot(ns, linear, marker="o", label="Linear Search (O(n))")
    plt.plot(ns, binary, marker="o", label="Binary Search (O(log n))")
    plt.xlabel("Input size (n)")
    plt.ylabel("Average time per search (microseconds)")
    plt.title("Linear Search vs Binary Search - Empirical Performance")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    print(f"Saved plot to {path}")

    # Log-scale version, since linear vs log growth is hard to see linearly
    plt.figure(figsize=(9, 6))
    plt.plot(ns, linear, marker="o", label="Linear Search (O(n))")
    plt.plot(ns, binary, marker="o", label="Binary Search (O(log n))")
    plt.xlabel("Input size (n)")
    plt.ylabel("Average time per search (microseconds, log scale)")
    plt.yscale("log")
    plt.title("Linear Search vs Binary Search (log scale)")
    plt.legend()
    plt.grid(True, alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(path.replace(".png", "_logscale.png"), dpi=150)
    print(f"Saved log-scale plot to {path.replace('.png', '_logscale.png')}")


if __name__ == "__main__":
    results = run_benchmark()
    save_csv(results)
    plot_results(results)
