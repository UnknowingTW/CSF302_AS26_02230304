"""Closest pair of camera traps: brute force and divide and conquer."""
import math
import time


def _check(points):
    if len(points) < 2:
        raise ValueError("need at least 2 points")


def closest_pair_brute(points, time_limit=None):
    """Compare every pair, Theta(n^2). Returns (d, i, j) with i < j.

    If time_limit (seconds) is given and exceeded, returns None.
    """
    _check(points)
    n = len(points)
    best = math.inf
    bi = bj = 0
    deadline = None if time_limit is None else time.perf_counter() + time_limit
    for i in range(n - 1):
        xi, yi = points[i]
        for j in range(i + 1, n):
            dx = points[j][0] - xi
            dy = points[j][1] - yi
            d2 = dx * dx + dy * dy
            if d2 < best:
                best, bi, bj = d2, i, j
        if deadline is not None and (i & 63) == 0 and time.perf_counter() > deadline:
            return None
    return (math.sqrt(best), bi, bj)


def closest_pair(points):
    """Divide and conquer, Theta(n log n). Returns (d, i, j) with i < j."""
    _check(points)
    n = len(points)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    # Sort once by x (ties by y, then index). Indices keep the original positions.
    order = sorted(range(n), key=lambda k: (xs[k], ys[k], k))

    def sq(a, b):
        dx = xs[a] - xs[b]
        dy = ys[a] - ys[b]
        return dx * dx + dy * dy

    def solve(lo, hi):
        """Closest pair among order[lo:hi]. Returns (best_sq, i, j, indices sorted by y)."""
        size = hi - lo
        if size <= 3:  # base case: brute force on at most 3 points
            best, bi, bj = math.inf, -1, -1
            for a in range(lo, hi):
                for b in range(a + 1, hi):
                    d2 = sq(order[a], order[b])
                    if d2 < best:
                        best, bi, bj = d2, order[a], order[b]
            return best, bi, bj, sorted(order[lo:hi], key=ys.__getitem__)

        mid = (lo + hi) // 2
        mid_x = xs[order[mid]]                      # dividing line
        dl, il, jl, yl = solve(lo, mid)             # T(n/2)
        dr, ir, jr, yr = solve(mid, hi)             # T(n/2)
        if dl <= dr:
            best, bi, bj = dl, il, jl
        else:
            best, bi, bj = dr, ir, jr
        # Merge the two y-sorted lists in O(n) (timsort merges two runs in linear time).
        merged = sorted(yl + yr, key=ys.__getitem__)

        # Strip of width 2*delta around the dividing line, still sorted by y.
        strip = [k for k in merged if (xs[k] - mid_x) ** 2 < best]
        m = len(strip)
        for a in range(m):
            ka = strip[a]
            for b in range(a + 1, m):
                kb = strip[b]
                dy = ys[kb] - ys[ka]
                if dy * dy >= best:                 # at most ~7 neighbours pass this test
                    break
                d2 = sq(ka, kb)
                if d2 < best:
                    best, bi, bj = d2, ka, kb
        return best, bi, bj, merged

    d2, i, j, _ = solve(0, n)
    if i > j:
        i, j = j, i
    return (math.sqrt(d2), i, j)
