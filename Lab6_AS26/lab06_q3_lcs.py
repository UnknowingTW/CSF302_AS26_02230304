"""Lab 06 - Q3: Longest common subsequence (table, reconstruction, two rows, brute force, diff)."""
import random
import sys
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def lcs_table(X, Y):
    """c[i][j] = length of an LCS of X[:i] and Y[:j]. Filled bottom-up."""
    c = [[0] * (len(Y) + 1) for _ in range(len(X) + 1)]
    for i in range(1, len(X) + 1):
        for j in range(1, len(Y) + 1):
            if X[i - 1] == Y[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])
    return c


def print_table(c, X, Y):
    print("      " + "  ".join(f"{ch:>2}" for ch in " " + Y))
    for i in range(len(X) + 1):
        label = " " if i == 0 else X[i - 1]
        print(f"  {label:>2}  " + "  ".join(f"{v:>2}" for v in c[i]))


def reconstruct(c, X, Y):
    """Walk back from c[m][n] to build one LCS."""
    i, j, out = len(X), len(Y), []
    while i > 0 and j > 0:
        if X[i - 1] == Y[j - 1]:
            out.append(X[i - 1]); i -= 1; j -= 1
        elif c[i - 1][j] >= c[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


def lcs_length_two_rows(X, Y):
    """Length only, using two rows. Space O(min(m, n)) instead of O(mn)."""
    if len(Y) > len(X):
        X, Y = Y, X                       # keep the rows short
    prev = [0] * (len(Y) + 1)
    for ch in X:
        cur = [0] * (len(Y) + 1)
        for j in range(1, len(Y) + 1):
            cur[j] = prev[j - 1] + 1 if ch == Y[j - 1] else max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1]


def is_subsequence(sub, Y):
    it = iter(Y)
    return all(ch in it for ch in sub)


def lcs_brute_force(X, Y):
    """Try every subsequence of X (2^m of them). Returns the length of the best one."""
    best = 0
    m = len(X)
    for mask in range(1 << m):
        sub = [X[i] for i in range(m) if mask >> i & 1]
        if len(sub) > best and is_subsequence(sub, Y):
            best = len(sub)
    return best


def diff_lines(a, b):
    """Line diff using an LCS of the two lists of lines. Returns list of (mark, line)."""
    n, m = len(a), len(b)
    c = [[0] * (m + 1) for _ in range(n + 1)]          # LCS of a[i:] and b[j:]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            c[i][j] = c[i + 1][j + 1] + 1 if a[i] == b[j] else max(c[i + 1][j], c[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if a[i] == b[j]:
            out.append((" ", a[i])); i += 1; j += 1
        elif c[i + 1][j] >= c[i][j + 1]:
            out.append(("-", a[i])); i += 1
        else:
            out.append(("+", b[j])); j += 1
    out += [("-", x) for x in a[i:]] + [("+", x) for x in b[j:]]
    return out, c[0][0]


def diff_files(path_a, path_b):
    a = open(path_a).read().splitlines()
    b = open(path_b).read().splitlines()
    result, lcs_len = diff_lines(a, b)
    assert [x for mk, x in result if mk != "+"] == a
    assert [x for mk, x in result if mk != "-"] == b
    print(f"--- {path_a}\n+++ {path_b}")
    for mark, line in result:
        print(f"{mark} {line}")
    same = sum(1 for mk, _ in result if mk == " ")
    print(f"\nUnchanged: {same} (equals LCS length {lcs_len}), "
          f"removed: {sum(mk == '-' for mk, _ in result)}, added: {sum(mk == '+' for mk, _ in result)}")


def main():
    X, Y = "ABCBDAB", "BDCABA"
    c = lcs_table(X, Y)
    print(f"X = {X}, Y = {Y}\n\nLCS table (rows = X, columns = Y):")
    print_table(c, X, Y)
    lcs = reconstruct(c, X, Y)
    print(f"\nLength = {c[-1][-1]}, one LCS = {lcs}")
    assert is_subsequence(lcs, X) and is_subsequence(lcs, Y) and len(lcs) == c[-1][-1]
    print("Two-row version gives length:", lcs_length_two_rows(X, Y))

    rng = random.Random(5)
    for _ in range(1000):
        a = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 12)))
        b = "".join(rng.choice("ABC") for _ in range(rng.randint(0, 12)))
        t = lcs_table(a, b)
        assert lcs_length_two_rows(a, b) == t[-1][-1] == lcs_brute_force(a, b)
        assert len(reconstruct(t, a, b)) == t[-1][-1]
    print("1000 random tests: table, two-row version and brute force all agree.")

    print(f"\n{'n':>3} {'LCS':>4} {'DP time (s)':>14} {'brute force (s)':>16}")
    ns, t_dp, t_bf = list(range(5, 19)), [], []
    for n in ns:
        x = "".join(rng.choice("ABCD") for _ in range(n))
        y = "".join(rng.choice("ABCD") for _ in range(n))
        loops = 200
        t = time.perf_counter()
        for _ in range(loops):
            res = lcs_table(x, y)[-1][-1]
        d = (time.perf_counter() - t) / loops
        t = time.perf_counter()
        bf = lcs_brute_force(x, y)
        b = time.perf_counter() - t
        assert bf == res
        t_dp.append(d); t_bf.append(b)
        print(f"{n:>3} {res:>4} {d:>14.6f} {b:>16.6f}", flush=True)

    plt.figure(figsize=(7, 4.5))
    plt.plot(ns, t_bf, "o-", label="Brute force O(2^m n)")
    plt.plot(ns, t_dp, "s-", label="DP O(mn)")
    plt.yscale("log"); plt.xlabel("String length"); plt.ylabel("Time (s)")
    plt.title("Q3: LCS running time")
    plt.grid(True, which="both", alpha=0.3); plt.legend()
    plt.tight_layout(); plt.savefig("lab6_q3_plot.png", dpi=140)
    print("Saved plot to lab6_q3_plot.png")

    print("\n=== Diff of two text files ===")
    diff_files("file_a.txt", "file_b.txt")


if __name__ == "__main__":
    if len(sys.argv) == 3:                  # python lab06_q3_lcs.py old.txt new.txt
        diff_files(sys.argv[1], sys.argv[2])
    else:
        main()
