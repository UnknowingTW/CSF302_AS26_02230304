"""Lab 3, Q2: grade-school vs Karatsuba multiplication on digit arrays.

A number is a list of decimal digits, LEAST significant digit first, so
[3, 2, 1] means 123.  No native big-integer arithmetic is used in the algorithms;
Python's int is only used to check answers and to print.
"""
import random
import time

BASE_CASE = 4          # use grade-school when both operands have <= 4 digits


class Counter:
    digit_mults = 0


# ---------- helpers on digit lists ------------------------------------------
def from_int(n):
    return [int(c) for c in reversed(str(n))] or [0]


def from_str(s):
    return [int(c) for c in reversed(s.strip())]


def to_str(d):
    d = trim(list(d))
    return "".join(map(str, reversed(d)))


def trim(d):
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d


def pad(d, n):
    return d + [0] * (n - len(d))


def add(a, b):
    n = max(len(a), len(b))
    a, b = pad(a, n), pad(b, n)
    out, carry = [], 0
    for x, y in zip(a, b):
        s = x + y + carry
        out.append(s % 10)
        carry = s // 10
    if carry:
        out.append(carry)
    return out


def sub(a, b):
    """a - b, assuming a >= b."""
    n = max(len(a), len(b))
    a, b = pad(a, n), pad(b, n)
    out, borrow = [], 0
    for x, y in zip(a, b):
        s = x - y - borrow
        if s < 0:
            s += 10
            borrow = 1
        else:
            borrow = 0
        out.append(s)
    return trim(out)


def shift(d, k):
    """Multiply by 10^k."""
    return [0] * k + d if d != [0] else [0]


# ---------- traditional (grade-school) --------------------------------------
def school(a, b):
    res = [0] * (len(a) + len(b))
    for i, x in enumerate(a):
        carry = 0
        for j, y in enumerate(b):
            Counter.digit_mults += 1
            cur = res[i + j] + x * y + carry
            res[i + j] = cur % 10
            carry = cur // 10
        res[i + len(b)] += carry
    return trim(res)


# ---------- Karatsuba -------------------------------------------------------
def karatsuba(a, b):
    n = max(len(a), len(b))
    if n <= BASE_CASE:
        return school(a, b)
    if n % 2:                       # make n even so both halves have equal size
        n += 1
    a, b = pad(a, n), pad(b, n)     # pad to the same length in EVERY call
    h = n // 2
    a0, a1 = trim(a[:h]), trim(a[h:])      # a = a1 * 10^h + a0
    b0, b1 = trim(b[:h]), trim(b[h:])
    z0 = karatsuba(a0, b0)
    z2 = karatsuba(a1, b1)
    # (a0 + a1) and (b0 + b1) may have h + 1 digits because of the carry;
    # the next call pads them to the same length again.
    z1 = karatsuba(add(a0, a1), add(b0, b1))
    mid = sub(sub(z1, z0), z2)             # a0*b1 + a1*b0
    return trim(add(add(z0, shift(mid, h)), shift(z2, 2 * h)))


def random_digits(n, rng):
    d = [rng.randint(0, 9) for _ in range(n - 1)] + [rng.randint(1, 9)]   # no leading zero
    return d


def counted(fn, a, b):
    Counter.digit_mults = 0
    r = fn(a, b)
    return r, Counter.digit_mults


def best_time(fn, a, b, repeats):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn(a, b)
        best = min(best, time.perf_counter() - t)
    return best


if __name__ == "__main__":
    rng = random.Random(5)

    # manual input example
    x, y = "123456789012345678901234567890", "987654321098765432109876543210"
    p1, m1 = counted(school, from_str(x), from_str(y))
    p2, m2 = counted(karatsuba, from_str(x), from_str(y))
    print(f"x = {x}\ny = {y}")
    print(f"school    : {to_str(p1)}   ({m1} digit mults)")
    print(f"karatsuba : {to_str(p2)}   ({m2} digit mults)")
    print("match:", to_str(p1) == to_str(p2) == str(int(x) * int(y)), "\n")

    # verification: every size, random + hard cases
    sizes = [8, 16, 32, 64, 128, 256, 512, 1024]
    ok = total = 0
    for n in sizes:
        cases = [(random_digits(n, rng), random_digits(n, rng)) for _ in range(30)]
        cases.append(([9] * n, [9] * n))                       # all nines: maximum carries
        cases.append((from_int(10 ** (n - 1)), from_int(10 ** (n - 1))))   # 1000...0
        cases.append((random_digits(n, rng), [0]))              # times zero
        cases.append((random_digits(n, rng), [1]))              # times one
        cases.append((random_digits(n, rng), random_digits(n // 3 + 1, rng)))  # different lengths
        for a, b in cases:
            total += 1
            r_school, r_kara = school(a, b), karatsuba(a, b)
            ok += to_str(r_school) == to_str(r_kara) == str(int(to_str(a)) * int(to_str(b)))
    print(f"verification: school == Karatsuba == Python int in {ok}/{total} test cases\n")

    # counts and times
    print(f"{'digits':>6} {'school mults':>13} {'karatsuba mults':>16} {'ratio':>6} {'t_school ms':>12} {'t_karatsuba ms':>15}")
    extra = [2048, 4096]
    for n in sizes + extra:
        a, b = random_digits(n, rng), random_digits(n, rng)
        _, ms = counted(school, a, b)
        _, mk = counted(karatsuba, a, b)
        reps = 5 if n <= 1024 else 2
        ts = best_time(school, a, b, reps) * 1000
        tk = best_time(karatsuba, a, b, reps) * 1000
        mark = "  (extra size)" if n in extra else ""
        print(f"{n:>6} {ms:>13} {mk:>16} {mk / ms:>6.2f} {ts:>12.2f} {tk:>15.2f}{mark}")
