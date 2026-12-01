"""Lab 7, Q4: randomized algorithms."""
import random
import statistics
import time
from math import isqrt


# ---------- Q4.1 randomized quickselect -------------------------------------
def quickselect(a, k, rng=random):
    """k-th smallest (k = 1 is the minimum).  Works on a copy; 3-way partition."""
    a = list(a)
    lo, hi = 0, len(a) - 1
    k -= 1
    while True:
        if lo == hi:
            return a[lo]
        pivot = a[rng.randint(lo, hi)]
        lt, i, gt = lo, lo, hi
        while i <= gt:
            x = a[i]
            if x < pivot:
                a[lt], a[i] = x, a[lt]; lt += 1; i += 1
            elif x > pivot:
                a[gt], a[i] = a[i], a[gt]; gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return pivot


# ---------- Q4.2 Miller-Rabin and trial division ----------------------------
def is_strong_probable_prime(n, a):
    """One Miller-Rabin round with base a.  False means 'definitely composite'."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def miller_rabin(n, rounds=20, rng=random):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % p == 0:
            return n == p
    for _ in range(rounds):
        if not is_strong_probable_prime(n, rng.randint(2, n - 2)):
            return False
    return True


def trial_division(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


def timed(fn, *args):
    t = time.perf_counter()
    r = fn(*args)
    return r, time.perf_counter() - t


if __name__ == "__main__":
    rng = random.Random(2024)

    # Q4.1
    print("Q4.1 quickselect (median) vs sorted(a)[k]; times in ms, best of 3")
    print(f"     {'n':>9} {'quickselect':>12} {'sort+index':>11} {'ratio':>7}")
    rows = []
    for n in (10 ** 4, 10 ** 5, 10 ** 6):
        a = [rng.randint(0, 10 ** 9) for _ in range(n)]
        k = n // 2
        tq, ts = [], []
        for _ in range(3):
            r1, t1 = timed(quickselect, a, k, rng)
            r2, t2 = timed(lambda: sorted(a)[k - 1])
            assert r1 == r2
            tq.append(t1); ts.append(t2)
        rows.append((n, min(tq) * 1000, min(ts) * 1000))
        print(f"     {n:>9} {min(tq) * 1000:>12.2f} {min(ts) * 1000:>11.2f} {min(tq) / min(ts):>7.2f}")
    ok = 0
    for _ in range(2000):                       # correctness on random small inputs, with duplicates
        a = [rng.randint(0, 20) for _ in range(rng.randint(1, 40))]
        k = rng.randint(1, len(a))
        ok += quickselect(a, k, rng) == sorted(a)[k - 1]
    print(f"     correct on {ok}/2000 random small inputs (with duplicates)")

    # pure-Python sort as a fairer comparison (same language as quickselect)
    import sorts
    print("     fair comparison: quickselect vs my quicksort_improved (both pure Python), ms")
    for n in (10 ** 4, 10 ** 5):
        a = [rng.randint(0, 10 ** 9) for _ in range(n)]
        tq = min(timed(quickselect, a, n // 2, rng)[1] for _ in range(3)) * 1000
        def mysort():
            b = list(a); sorts.quicksort_improved(b, 16); return b[n // 2 - 1]
        tm = min(timed(mysort)[1] for _ in range(3)) * 1000
        print(f"     {n:>9} quickselect {tq:8.2f}   quicksort_improved+index {tm:8.2f}   ratio {tq / tm:.2f}")

    # Q4.2
    print("\nQ4.2 Miller-Rabin vs trial division on 20 random 12-digit numbers")
    nums = [rng.randint(10 ** 11, 10 ** 12 - 1) for _ in range(20)]
    agree, tm_total, td_total = 0, 0.0, 0.0
    print(f"     {'number':>14} {'MR':>6} {'trial':>6} {'MR us':>8} {'trial us':>10}")
    for n in nums:
        r1, t1 = timed(miller_rabin, n, 20, rng)
        r2, t2 = timed(trial_division, n)
        agree += r1 == r2
        tm_total += t1; td_total += t2
        print(f"     {n:>14} {str(r1):>6} {str(r2):>6} {t1 * 1e6:>8.1f} {t2 * 1e6:>10.1f}")
    print(f"     agree on {agree}/20; primes among them: {sum(trial_division(n) for n in nums)}")
    print(f"     total time: Miller-Rabin {tm_total * 1000:.3f} ms, trial division {td_total * 1000:.3f} ms")

    # random numbers are almost all composite and stop early, so also test real primes
    primes = []
    while len(primes) < 20:
        c = rng.randint(10 ** 11, 10 ** 12 - 1) | 1
        if trial_division(c):
            primes.append(c)
    t_m = sum(timed(miller_rabin, p, 20, rng)[1] for p in primes)
    t_t = sum(timed(trial_division, p)[1] for p in primes)
    print(f"     20 12-digit PRIMES: Miller-Rabin says prime for "
          f"{sum(miller_rabin(p, 20, rng) for p in primes)}/20; "
          f"time MR {t_m * 1000:.3f} ms vs trial {t_t * 1000:.1f} ms  (x{t_t / t_m:.0f})")
    # exhaustive check below 20000
    bad = sum(miller_rabin(n, 20, rng) != trial_division(n) for n in range(0, 20000))
    print(f"     disagreements for all n < 20000: {bad}")

    # Q4.3
    n = 561
    trials = 1000
    said_prime = sum(is_strong_probable_prime(n, rng.randint(2, n - 2)) for _ in range(trials))
    liars = [a for a in range(2, n - 1) if is_strong_probable_prime(n, a)]
    print(f"\nQ4.3 561 = 3 x 11 x 17 (Carmichael), 1 round, {trials} runs")
    print(f"     answered 'prime' {said_prime} times = {said_prime / trials:.1%}")
    print(f"     exact: {len(liars)} of the {n - 3} bases 2..{n - 2} are 'strong liars' -> {len(liars) / (n - 3):.1%}")
    print(f"     (a plain Fermat test would be fooled by every base coprime to 561: "
          f"{sum(pow(a, 560, 561) == 1 for a in range(2, 560))} of 559 bases)")
    print(f"     with k rounds the chance of a wrong 'prime' is at most {len(liars) / (n - 3):.3f}^k")
