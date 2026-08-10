
import random
import time
import csv
import matplotlib.pyplot as plt

INPUT_SIZES = [100, 500, 1000, 2000, 4000, 8000]
TRIALS = 3  # lower this if bubble sort at n=8000 is too slow on your machine


def bubble_sort(arr):
    a = arr[:]
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def merge_sort(arr):
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def time_sort(sort_fn, data):
    start = time.perf_counter()
    sort_fn(data)
    end = time.perf_counter()
    return end - start


def run_benchmark():
    results = []

    for n in INPUT_SIZES:
        print(f"\n--- n = {n:,} ---")
        bubble_times = []
        merge_times = []

        for trial in range(TRIALS):
            data = [random.randint(0, n * 10) for _ in range(n)]

            bt = time_sort(bubble_sort, data)
            mt = time_sort(merge_sort, data)

            bubble_times.append(bt)
            merge_times.append(mt)

            print(f"  trial {trial + 1}: bubble={bt:.4f}s  merge={mt:.4f}s")

        avg_bubble = sum(bubble_times) / TRIALS
        avg_merge = sum(merge_times) / TRIALS
        results.append((n, avg_bubble, avg_merge))
        print(f"  avg: bubble={avg_bubble:.4f}s  merge={avg_merge:.4f}s")

    return results


def save_csv(results, path="q2_results.csv"):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "avg_bubble_sort_time_sec", "avg_merge_sort_time_sec"])
        writer.writerows(results)
    print(f"\nSaved results to {path}")


def plot_results(results, path="q2_plot.png"):
    ns = [r[0] for r in results]
    bubble = [r[1] for r in results]
    merge = [r[2] for r in results]

    plt.figure(figsize=(9, 6))
    plt.plot(ns, bubble, marker="o", label="Bubble Sort (O(n^2))")
    plt.plot(ns, merge, marker="o", label="Merge Sort (O(n log n))")
    plt.xlabel("Input size (n)")
    plt.ylabel("Average time (seconds)")
    plt.title("Bubble Sort vs Merge Sort - Empirical Performance")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    print(f"Saved plot to {path}")

    plt.figure(figsize=(9, 6))
    plt.plot(ns, bubble, marker="o", label="Bubble Sort (O(n^2))")
    plt.plot(ns, merge, marker="o", label="Merge Sort (O(n log n))")
    plt.xlabel("Input size (n)")
    plt.ylabel("Average time (seconds, log scale)")
    plt.yscale("log")
    plt.title("Bubble Sort vs Merge Sort (log scale)")
    plt.legend()
    plt.grid(True, alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(path.replace(".png", "_logscale.png"), dpi=150)
    print(f"Saved log-scale plot to {path.replace('.png', '_logscale.png')}")


if __name__ == "__main__":
    results = run_benchmark()
    save_csv(results)
    plot_results(results)
