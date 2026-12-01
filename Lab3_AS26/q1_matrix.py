"""Lab 3, Q1: traditional vs Strassen matrix multiplication (square, n = power of 2)."""
import random
import sys
import time


class Counter:
    mults = 0


def traditional(A, B):
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = 0
            for k in range(n):
                s += A[i][k] * B[k][j]
            C[i][j] = s
    Counter.mults += n ** 3
    return C


def add(A, B): return [[x + y for x, y in zip(r, s)] for r, s in zip(A, B)]
def sub(A, B): return [[x - y for x, y in zip(r, s)] for r, s in zip(A, B)]


def split(M):
    h = len(M) // 2
    return ([r[:h] for r in M[:h]], [r[h:] for r in M[:h]],
            [r[:h] for r in M[h:]], [r[h:] for r in M[h:]])


def join(C11, C12, C21, C22):
    return [a + b for a, b in zip(C11, C12)] + [a + b for a, b in zip(C21, C22)]


def strassen(A, B, cutoff=1):
    """Below or at `cutoff` the traditional method is used.  cutoff=1 is pure Strassen."""
    n = len(A)
    if n <= cutoff:
        return traditional(A, B)
    A11, A12, A21, A22 = split(A)
    B11, B12, B21, B22 = split(B)
    M1 = strassen(add(A11, A22), add(B11, B22), cutoff)
    M2 = strassen(add(A21, A22), B11, cutoff)
    M3 = strassen(A11, sub(B12, B22), cutoff)
    M4 = strassen(A22, sub(B21, B11), cutoff)
    M5 = strassen(add(A11, A12), B22, cutoff)
    M6 = strassen(sub(A21, A11), add(B11, B12), cutoff)
    M7 = strassen(sub(A12, A22), add(B21, B22), cutoff)
    C11 = add(sub(add(M1, M4), M5), M7)
    C12 = add(M3, M5)
    C21 = add(M2, M4)
    C22 = add(sub(add(M1, M3), M2), M6)
    return join(C11, C12, C21, C22)


def random_matrix(n, rng, lo=-9, hi=9):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]


def read_matrix(text):
    """Manual input: rows separated by newlines, numbers by spaces."""
    return [list(map(int, line.split())) for line in text.strip().splitlines()]


def show(M, name):
    print(name + " =")
    for r in M:
        print("  " + " ".join(f"{x:5d}" for x in r))


def count(fn, *args):
    Counter.mults = 0
    r = fn(*args)
    return r, Counter.mults


def best_time(fn, *args, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn(*args)
        best = min(best, time.perf_counter() - t)
    return best


if __name__ == "__main__":
    rng = random.Random(3)

    # Q1.4 / Q1.5: manual input example and display
    A = read_matrix("1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16")
    B = read_matrix("2 0 1 3\n1 1 0 2\n0 4 1 1\n3 2 2 0")
    C1, m1 = count(traditional, A, B)
    C2, m2 = count(strassen, A, B, 1)
    show(A, "A"); show(B, "B")
    show(C1, "Traditional A x B"); show(C2, "Strassen    A x B")
    print(f"match: {C1 == C2}   (scalar multiplications: traditional {m1}, Strassen {m2})\n")

    # verification on random matrices of every size
    ok = 0
    total = 0
    for n in (2, 4, 8, 16, 32, 64, 128):
        for _ in range(10):
            A, B = random_matrix(n, rng), random_matrix(n, rng)
            for c in (1, 2, 8, 32):
                total += 1
                ok += strassen(A, B, c) == traditional(A, B)
    print(f"verification: Strassen == traditional in {ok}/{total} random tests (sizes 2..128, cutoffs 1,2,8,32)\n")

    # Q1.6 counts and times
    print("Scalar multiplications and time (pure Strassen, cutoff 1; time in ms, best of 3)")
    print(f"{'n':>4} {'traditional':>12} {'Strassen':>10} {'saving':>7} {'t_trad':>9} {'t_strassen':>11}")
    for n in (2, 4, 8, 16, 32, 64, 128):
        A, B = random_matrix(n, rng), random_matrix(n, rng)
        _, mt = count(traditional, A, B)
        _, ms = count(strassen, A, B, 1)
        tt = best_time(traditional, A, B) * 1000
        ts = best_time(strassen, A, B, 1) * 1000
        print(f"{n:>4} {mt:>12} {ms:>10} {1 - ms / mt:>7.1%} {tt:>9.3f} {ts:>11.3f}")

    print("\nCutoff experiment (time in ms, best of 5; cutoff = switch to traditional when n <= cutoff;"
          " 'n' = pure traditional)")
    cuts = [1, 2, 4, 8, 16, 32, 64]
    print(f"{'size':>5} " + " ".join(f"{('c=' + str(c)):>8}" for c in cuts) + f" {'trad':>8}  best")
    for n in (32, 64, 128):
        A, B = random_matrix(n, rng), random_matrix(n, rng)
        ts = {}
        for rep in range(5):                       # interleave to cancel machine drift
            for c in cuts + [n]:
                if c > n:
                    continue
                t = best_time(strassen, A, B, c, repeats=1) * 1000
                ts[c] = min(ts.get(c, 1e9), t)
        row = " ".join(f"{ts[c]:>8.2f}" if c < n else f"{'-':>8}" for c in cuts)
        best = min(ts, key=ts.get)
        print(f"{n:>5} {row} {ts[n]:>8.2f}  {'traditional' if best == n else 'cutoff ' + str(best)}")
    A, B = random_matrix(128, rng), random_matrix(128, rng)
    print("\nScalar multiplications at n = 128 for each cutoff:")
    for c in cuts:
        print(f"  cutoff {c:>3}: {count(strassen, A, B, c)[1]:>9}")
    print(f"  traditional: {128 ** 3:>9}")
