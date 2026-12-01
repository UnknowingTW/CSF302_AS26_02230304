"""Lab 05 - Q3: Counting inversions and Kendall tau distance."""
import random
import sys
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DEFAULT_MOVIES = ["Inception", "Titanic", "The Matrix", "Frozen", "Avatar",
                  "Joker", "Up", "Parasite", "Coco", "Gladiator"]


def inversions_brute(a):
    """Check every pair (i < j) and count those with a[i] > a[j]. Time O(n^2)."""
    n, count = len(a), 0
    for i in range(n - 1):
        x = a[i]
        for j in range(i + 1, n):
            if x > a[j]:
                count += 1
    return count


def inversions_merge(a):
    """Merge sort that also counts inversions. Time O(n log n). Does not change a."""
    def sort(lst):
        if len(lst) <= 1:
            return lst, 0
        mid = len(lst) // 2
        left, cl = sort(lst[:mid])
        right, cr = sort(lst[mid:])
        out, i, j, cross = [], 0, 0, 0
        nl, nr = len(left), len(right)
        while i < nl and j < nr:
            if left[i] <= right[j]:             # equal values are not inversions
                out.append(left[i]); i += 1
            else:
                out.append(right[j]); j += 1
                cross += nl - i                 # right[j] is smaller than all left[i:]
        out.extend(left[i:]); out.extend(right[j:])
        return out, cl + cr + cross

    return sort(list(a))[1]


def kendall_tau_distance(rank_a, rank_b):
    """rank_a, rank_b: movie numbers listed from favourite to least favourite.
    Distance = number of pairs of movies that the two users order differently."""
    position_in_a = {movie: p for p, movie in enumerate(rank_a)}
    sequence = [position_in_a[m] for m in rank_b]      # B's list written in A's positions
    return inversions_merge(sequence), inversions_brute(sequence)


def read_ranking(user, movies):
    n = len(movies)
    while True:
        text = input(f"{user}: enter the movie numbers from favourite to least favourite "
                     f"({n} numbers, separated by spaces): ")
        try:
            r = [int(x) for x in text.split()]
        except ValueError:
            print("  Please type numbers only."); continue
        if sorted(r) == list(range(1, n + 1)):
            return r
        print(f"  Each number from 1 to {n} must appear exactly once. Try again.")


def kendall_program():
    print("\n=== Kendall tau distance between two users' rankings ===")
    text = input("Enter 10 movie names separated by commas (blank = default list): ").strip()
    movies = [m.strip() for m in text.split(",")] if text else DEFAULT_MOVIES
    if len(movies) != 10:
        print("Need exactly 10 movies, using the default list."); movies = DEFAULT_MOVIES
    for i, m in enumerate(movies, 1):
        print(f"  {i:>2}. {m}")
    a = read_ranking("User 1", movies)
    b = read_ranking("User 2", movies)
    d, d_check = kendall_tau_distance(a, b)
    pairs = len(movies) * (len(movies) - 1) // 2
    tau = 1 - 2 * d / pairs
    print(f"\nKendall tau distance = {d} (out of {pairs} pairs; brute-force check gives {d_check})")
    print(f"Pairs the two users agree on: {pairs - d}")
    print(f"Kendall tau coefficient = {tau:.3f}  (1 = same ranking, -1 = opposite ranking)")
    print(f"Similarity = {100 * (1 - d / pairs):.1f}%")


def experiments():
    rng = random.Random(7)
    ok = True
    for _ in range(300):
        n = rng.randint(0, 2000) if _ % 10 == 0 else rng.randint(0, 60)
        a = [rng.randint(0, rng.choice([5, 100, 10 ** 6])) for _ in range(n)]
        ok &= inversions_brute(a) == inversions_merge(a)
    print("Check on 300 random arrays (size up to 2,000, some with duplicates): same answers =", ok)
    print("Edge cases: sorted ->", inversions_merge(list(range(100))),
          "| reverse n=100 ->", inversions_merge(list(range(100, 0, -1))), "(expected 4950)",
          "| all equal ->", inversions_merge([3] * 50))

    sizes = [1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000]
    LIMIT = 60.0
    print(f"\n{'n':>10} {'brute force (s)':>16} {'merge-based (s)':>16}")
    tb, tm, last = {}, {}, None
    stopped = False
    for n in sizes:
        a = [rng.randint(0, 10 ** 9) for _ in range(n)]
        t = time.perf_counter(); inversions_merge(a); tm[n] = time.perf_counter() - t
        if not stopped and last is not None:
            projected = last[1] * (n / last[0]) ** 2     # quadratic growth
            if projected > LIMIT:
                stopped = True
        if not stopped:
            t = time.perf_counter(); inversions_brute(a); tb[n] = time.perf_counter() - t
            last = (n, tb[n])
            if tb[n] > LIMIT:
                stopped = True
        bf = f"{tb[n]:.3f}" if n in tb else f"stopped (> {LIMIT:.0f} s)"
        print(f"{n:>10,} {bf:>16} {tm[n]:>16.3f}", flush=True)

    plt.figure(figsize=(7, 4.5))
    plt.plot(list(tb), list(tb.values()), "o-", label="Brute force O(n^2)")
    plt.plot(list(tm), list(tm.values()), "s-", label="Merge sort based O(n log n)")
    plt.xscale("log"); plt.yscale("log")
    plt.xlabel("n"); plt.ylabel("Time (s)")
    plt.title("Q3: Counting inversions")
    plt.grid(True, which="both", alpha=0.3); plt.legend()
    plt.tight_layout(); plt.savefig("lab5_q3_plot.png", dpi=140)
    print("Saved plot to lab5_q3_plot.png")


if __name__ == "__main__":
    if "--kendall" in sys.argv:
        kendall_program()
    else:
        experiments()
        kendall_program()
