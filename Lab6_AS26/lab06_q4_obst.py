"""Lab 06 - Q4 (optional): Optimal binary search tree."""


def optimal_bst(p, q):
    """p[1..n] key probabilities (p[0] unused), q[0..n] dummy-key probabilities."""
    n = len(p) - 1
    e = [[0.0] * (n + 1) for _ in range(n + 2)]
    w = [[0.0] * (n + 1) for _ in range(n + 2)]
    root = [[0] * (n + 1) for _ in range(n + 2)]
    for i in range(1, n + 2):
        e[i][i - 1] = q[i - 1]
        w[i][i - 1] = q[i - 1]
    for length in range(1, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            e[i][j] = float("inf")
            w[i][j] = w[i][j - 1] + p[j] + q[j]
            for r in range(i, j + 1):
                t = e[i][r - 1] + e[r + 1][j] + w[i][j]
                if t < e[i][j]:
                    e[i][j], root[i][j] = t, r
    return e, w, root


def print_tree(root, i, j, indent="", label=""):
    if j < i:
        print(f"{indent}{label}d{j}")
        return
    r = root[i][j]
    print(f"{indent}{label}k{r}")
    print_tree(root, i, r - 1, indent + "    ", "left : ")
    print_tree(root, r + 1, j, indent + "    ", "right: ")


def brute_force_cost(p, q, i, j, depth):
    """Try every possible tree (no table). Cost = sum of probability * (depth + 1)."""
    if j < i:
        return q[j] * depth                   # dummy key d_j hangs at this depth
    return min(p[r] * depth + brute_force_cost(p, q, i, r - 1, depth + 1)
               + brute_force_cost(p, q, r + 1, j, depth + 1) for r in range(i, j + 1))


def main():
    p = [0, 0.15, 0.10, 0.05, 0.10, 0.20]          # p[0] unused
    q = [0.05, 0.10, 0.05, 0.05, 0.05, 0.10]
    n = len(p) - 1
    assert abs(sum(p) + sum(q) - 1) < 1e-9
    e, w, root = optimal_bst(p, q)
    print(f"Expected search cost e[1][{n}] = {e[1][n]:.2f}")
    bf = brute_force_cost(p, q, 1, n, 1)
    print(f"Brute force over all {42} trees gives {bf:.2f} -> {'match' if abs(bf - e[1][n]) < 1e-9 else 'MISMATCH'}")

    print("\nRoot table (row i, column j):")
    for i in range(1, n + 1):
        print("  ", " ".join(f"{root[i][j]:>2}" if j >= i else "  " for j in range(1, n + 1)))
    print("\ne table (expected cost of the best tree for k_i..k_j):")
    for i in range(1, n + 2):
        print("  ", " ".join(f"{e[i][j]:.2f}" if j >= i - 1 else "    " for j in range(0, n + 1)))

    print("\nStructure of the optimal tree (k = real key, d = dummy key):")
    print_tree(root, 1, n)


if __name__ == "__main__":
    main()
