"""Lab 3, Q3: binary vs ternary search, menu driven.

Comparison counting rule (matches the recurrences in the question):
  * Binary search, one round: 1 equality test + 1 'less than' test  -> 2 comparisons
  * Ternary search, one round: 2 probes (mid1, mid2), each with an equality test and a
    'less than' test                                                 -> up to 4 comparisons
A search stops as soon as an equality test succeeds.
"""
import math
import random
import sys


def binary_search(a, key):
    """Returns (index or -1, comparisons)."""
    lo, hi, c = 0, len(a) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        c += 1
        if a[mid] == key:
            return mid, c
        c += 1
        if key < a[mid]:
            hi = mid - 1
        else:
            lo = mid + 1
    return -1, c


def ternary_search(a, key):
    lo, hi, c = 0, len(a) - 1, 0
    while lo <= hi:
        third = (hi - lo) // 3
        m1, m2 = lo + third, hi - third
        c += 1
        if a[m1] == key:
            return m1, c
        c += 1
        if key < a[m1]:
            hi = m1 - 1
            continue
        c += 1
        if a[m2] == key:
            return m2, c
        c += 1
        if key < a[m2]:
            lo, hi = m1 + 1, m2 - 1
        else:
            lo = m2 + 1
    return -1, c


def make_array(n, rng):
    """n distinct even numbers in increasing order (so odd numbers are guaranteed absent)."""
    vals = rng.sample(range(0, 2 * 10 * n, 2), n)
    vals.sort()
    return vals


def best_case(a):
    """Key placed where the first probe lands: found after 1 comparison."""
    n = len(a)
    kb = a[(n - 1) // 2]
    third = (n - 1) // 3
    kt = a[third]
    return binary_search(a, kb)[1], ternary_search(a, kt)[1]


def absent_keys(a):
    """One absent key in every gap: before the first, between neighbours, after the last."""
    return [a[0] - 1] + [x + 1 for x in a]


def worst_case(a):
    """Try an absent key in all n + 1 gaps and keep the largest count (and the average)."""
    bs = [binary_search(a, k)[1] for k in absent_keys(a)]
    ts = [ternary_search(a, k)[1] for k in absent_keys(a)]
    return max(bs), max(ts), sum(bs) / len(bs), sum(ts) / len(ts)


def predicted(n):
    """Worst-case from the recurrences, solved: rounds * comparisons per round."""
    return 2 * (math.floor(math.log2(n)) + 1), 4 * math.ceil(math.log(n + 1, 3))


def table(sizes, rng):
    rows = []
    for n in sizes:
        a = make_array(n, rng)
        b1, t1 = best_case(a)
        bw, tw, bavg, tavg = worst_case(a)
        rows.append((n, b1, t1, bw, tw, bavg, tavg) + predicted(n))
    return rows


def print_table(rows):
    print(f"{'n':>7} | {'best bin':>8} {'best ter':>8} | {'worst bin':>9} {'2(lg n+1)':>10} |"
          f" {'worst ter':>9} {'4 log3(n+1)':>12} | {'avg bin':>8} {'avg ter':>8}")
    for n, b1, t1, bw, tw, ba, ta, pb, pt in rows:
        print(f"{n:>7} | {b1:>8} {t1:>8} | {bw:>9} {pb:>10} | {tw:>9} {pt:>12} | {ba:>8.1f} {ta:>8.1f}")


def menu():
    rng = random.Random(int(sys.argv[1])) if len(sys.argv) > 1 else random.Random()
    a = []
    while True:
        print("\n1 Generate n sorted random numbers   2 Display array   3 Binary search   4 Ternary search\n"
              "5 Best-case comparisons   6 Worst-case comparisons (key absent)   "
              "7 Table n = 10..100000   0 Exit")
        try:
            choice = input("choice> ").strip()
        except EOFError:
            return
        if choice == "0":
            return
        elif choice == "1":
            n = int(input("n> "))
            a = make_array(n, rng)
            print(f"generated {n} sorted numbers")
        elif choice == "7":
            print_table(table([10 ** k for k in range(1, 6)], rng))
        elif not a:
            print("generate the array first (option 1)")
        elif choice == "2":
            print(a if len(a) <= 50 else f"{a[:20]} ... {a[-10:]}   (n = {len(a)})")
        elif choice in ("3", "4"):
            key = int(input("key> "))
            idx, c = (binary_search if choice == "3" else ternary_search)(a, key)
            print(f"found at index {idx}" if idx >= 0 else "not found", f" ({c} comparisons)")
        elif choice == "5":
            b, t = best_case(a)
            print(f"n = {len(a)}: best case  binary = {b}   ternary = {t}")
        elif choice == "6":
            bw, tw, ba, ta = worst_case(a)
            print(f"n = {len(a)}: worst case (absent key)  binary = {bw}   ternary = {tw}")
        else:
            print("unknown choice")


if __name__ == "__main__":
    menu()
