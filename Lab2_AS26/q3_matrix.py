"""Lab 02 - Q3: Square matrix multiplication with operation counts."""
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIZES = [2, 4, 8, 16, 32, 64]


def multiply(A, B):
    """Classic multiplication. Returns (C, multiplications, additions).
    Each entry is a sum of n products, so it needs n multiplications and n-1 additions."""
    n = len(A)
    C = [[0] * n for _ in range(n)]
    mults = adds = 0
    for i in range(n):
        for j in range(n):
            total = A[i][0] * B[0][j]
            mults += 1
            for k in range(1, n):
                total += A[i][k] * B[k][j]
                mults += 1
                adds += 1
            C[i][j] = total
    return C, mults, adds


def random_matrix(n):
    return [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]


def read_matrix(n, name):
    print(f"Enter matrix {name} ({n} rows, {n} numbers per row, separated by spaces):")
    return [[int(x) for x in input().split()] for _ in range(n)]


def show(M, name):
    print(f"{name} =")
    for row in M:
        print("  " + " ".join(f"{x:5}" for x in row))


def main():
    n = int(input("Enter n (a power of 2: 2, 4, 8, 16, 32, 64): "))
    if n not in SIZES:
        print("n must be a power of 2 between 2 and 64."); return
    mode = input("Enter matrices manually (m) or generate randomly (r)? ").strip().lower()
    if mode == "m":
        A, B = read_matrix(n, "A"), read_matrix(n, "B")
    else:
        A, B = random_matrix(n), random_matrix(n)
    if n <= 8:
        show(A, "A"); show(B, "B")
    C, m, a = multiply(A, B)
    if n <= 8:
        show(C, "Result C = A x B")
    else:
        print(f"(Result is {n}x{n}, too big to display. Top-left corner: {C[0][:4]})")
    print(f"Scalar multiplications = {m}, additions = {a}")

    print(f"\n{'n':>4} {'multiplications':>16} {'additions':>10}")
    rows = []
    for size in SIZES:
        _, m, a = multiply(random_matrix(size), random_matrix(size))
        rows.append((size, m, a))
        print(f"{size:>4} {m:>16} {a:>10}")

    plt.figure(figsize=(7, 4.5))
    plt.plot(SIZES, [r[1] for r in rows], "o-", label="Multiplications (n^3)")
    plt.plot(SIZES, [r[2] for r in rows], "s-", label="Additions (n^2 (n-1))")
    plt.xlabel("n"); plt.ylabel("Count"); plt.xscale("log", base=2); plt.yscale("log")
    plt.title("Q3: Operation counts vs n"); plt.grid(True, which="both", alpha=0.3); plt.legend()
    plt.tight_layout(); plt.savefig("q3_plot.png", dpi=150)
    print("Saved plot to q3_plot.png")


if __name__ == "__main__":
    main()
