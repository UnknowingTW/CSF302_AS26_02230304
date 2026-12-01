"""Lab 06 - Q2: Matrix chain multiplication (bottom-up DP, parenthesisation, brute force)."""
import random


def matrix_chain_order(p):
    """p has n+1 numbers: matrix A_i is p[i-1] x p[i]. Returns tables m and s (1-based)."""
    n = len(p) - 1
    m = [[0] * (n + 1) for _ in range(n + 1)]
    s = [[0] * (n + 1) for _ in range(n + 1)]
    for length in range(2, n + 1):                   # chain length
        for i in range(1, n - length + 2):
            j = i + length - 1
            m[i][j] = float("inf")
            for k in range(i, j):                    # split between A_k and A_k+1
                cost = m[i][k] + m[k + 1][j] + p[i - 1] * p[k] * p[j]
                if cost < m[i][j]:
                    m[i][j], s[i][j] = cost, k
    return m, s


def parenthesise(s, i, j):
    if i == j:
        return f"A{i}"
    k = s[i][j]
    return "(" + parenthesise(s, i, k) + parenthesise(s, k + 1, j) + ")"


def brute_force(p, i, j):
    """Try every split recursively with no table. Only for short chains."""
    if i == j:
        return 0
    return min(brute_force(p, i, k) + brute_force(p, k + 1, j) + p[i - 1] * p[k] * p[j]
               for k in range(i, j))


def left_to_right_cost(p):
    """Cost of ((A1 A2) A3) ... An."""
    return sum(p[0] * p[i - 1] * p[i] for i in range(2, len(p)))


def left_to_right_string(n):
    text = "A1"
    for i in range(2, n + 1):
        text = f"({text}A{i})"
    return text


def solve(p, label=None):
    n = len(p) - 1
    m, s = matrix_chain_order(p)
    best = m[1][n]
    lr = left_to_right_cost(p)
    if label:
        print(label)
    print(f"  dimensions : <{', '.join(map(str, p))}>  ({n} matrices)")
    print(f"  minimum cost      : {best:,}")
    print(f"  parenthesisation  : {parenthesise(s, 1, n)}")
    print(f"  left-to-right cost: {lr:,}  order {left_to_right_string(n)}")
    if n <= 8:
        bf = brute_force(p, 1, n)
        print(f"  brute force       : {bf:,}  -> {'match' if bf == best else 'MISMATCH'}")
        assert bf == best
    print(f"  left-to-right is {lr / best:.2f} times the optimal cost")
    return m, s, best, lr


def main():
    print("=== Test 1: CLRS example ===")
    p1 = [30, 35, 15, 5, 10, 20, 25]
    m, s, best, lr = solve(p1)
    assert best == 15125
    print("  m table (minimum costs, row i, column j):")
    for i in range(1, 7):
        print("   ", " ".join(f"{m[i][j]:>6}" if j >= i else f"{'':>6}" for j in range(1, 7)))

    print("\n=== Test 2 ===")
    solve([5, 4, 6, 2, 7])

    print("\n=== 5 random chains (seed 6) ===")
    rng = random.Random(6)
    for t in range(1, 6):
        n = rng.randint(3, 8)
        p = [rng.randint(5, 60) for _ in range(n + 1)]
        solve(p, f"Random chain {t}")

    # Bigger automatic check
    ok = 0
    for _ in range(500):
        n = rng.randint(1, 8)
        p = [rng.randint(1, 40) for _ in range(n + 1)]
        m, s = matrix_chain_order(p)
        assert m[1][n] == brute_force(p, 1, n)
        ok += 1
    print(f"\nExtra check: DP matched brute force on {ok} random chains of 1 to 8 matrices.")


if __name__ == "__main__":
    main()
