"""Assignment 4: Booking the Hall.

A request is a tuple (start, finish, fee).
Two requests fit together if one finishes no later than the other starts.
Each function returns (total_fee, chosen) where chosen is a sorted list of indices.
"""
from bisect import bisect_right
from itertools import combinations


def greedy_earliest_finish(requests):
    """Sort by finish time, accept each request that fits. O(n log n)."""
    order = sorted(range(len(requests)), key=lambda i: (requests[i][1], requests[i][0]))
    chosen, last_end, total = [], None, 0
    for i in order:
        start, finish, fee = requests[i]
        if last_end is None or start >= last_end:
            chosen.append(i)
            total += fee
            last_end = finish
    return total, sorted(chosen)


def greedy_highest_fee(requests):
    """Sort by fee (highest first), accept each request that fits. O(n^2)."""
    order = sorted(range(len(requests)), key=lambda i: -requests[i][2])
    chosen, total = [], 0
    for i in order:
        s, f, fee = requests[i]
        # fits if it ends before, or starts after, every accepted request
        if all(f <= requests[j][0] or requests[j][1] <= s for j in chosen):
            chosen.append(i)
            total += fee
    return total, sorted(chosen)


def best_schedule(requests):
    """Dynamic programming. O(n log n)."""
    n = len(requests)
    order = sorted(range(n), key=lambda i: (requests[i][1], requests[i][0]))
    jobs = [requests[i] for i in order]
    finishes = [j[1] for j in jobs]

    # p[j] (1-based j) = number of requests among the first j-1 that fit before request j
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_right(finishes, jobs[j - 1][0], 0, j - 1)

    opt = [0] * (n + 1)
    for j in range(1, n + 1):
        take = jobs[j - 1][2] + opt[p[j]]
        opt[j] = max(opt[j - 1], take)

    # reconstruct
    chosen, j = [], n
    while j > 0:
        if jobs[j - 1][2] + opt[p[j]] > opt[j - 1]:
            chosen.append(order[j - 1])
            j = p[j]
        else:
            j -= 1
    return opt[n], sorted(chosen)


def _compatible(requests, idxs):
    ordered = sorted(idxs, key=lambda i: (requests[i][0], requests[i][1]))
    return all(requests[a][1] <= requests[b][0] for a, b in zip(ordered, ordered[1:]))


def brute_force(requests):
    """Try every subset (for checking only, n <= 15). O(2^n * n log n)."""
    n = len(requests)
    best_total, best_set = 0, []
    for mask in range(1 << n):
        idxs = [i for i in range(n) if mask >> i & 1]
        if _compatible(requests, idxs):
            total = sum(requests[i][2] for i in idxs)
            if total > best_total:
                best_total, best_set = total, idxs
    return best_total, best_set
