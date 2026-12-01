"""Lab 02 - Q2: Menu-driven Merge Sort analysis (comparisons and moves)."""
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(42)  # fixed seed so results can be repeated
SIZES = [256, 512, 1024, 2048, 4096, 8192]


def merge_sort(a, descending=False):
    """Sort list a and return (sorted_list, comparisons, moves).
    comparisons = element comparisons made while merging
    moves       = elements written into the merged output"""
    counts = [0, 0]  # [comparisons, moves]

    def sort(lst):
        if len(lst) <= 1:
            return lst
        mid = len(lst) // 2
        left, right = sort(lst[:mid]), sort(lst[mid:])
        out, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            counts[0] += 1
            take_left = left[i] >= right[j] if descending else left[i] <= right[j]
            if take_left:
                out.append(left[i]); i += 1
            else:
                out.append(right[j]); j += 1
            counts[1] += 1
        for x in left[i:]:
            out.append(x); counts[1] += 1
        for x in right[j:]:
            out.append(x); counts[1] += 1
        return out

    return sort(a), counts[0], counts[1]


def insertion_sort_desc(a):
    """Menu option 4: insertion sort, descending order."""
    a = a[:]
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0 and a[j] < key:
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = key
    return a


def make_data(kind, n):
    if kind == "random":
        return [random.randint(0, 100000) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    return list(range(n, 0, -1))  # descending


def step_table(kind):
    rows = []
    for n in SIZES:
        _, c, m = merge_sort(make_data(kind, n))
        rows.append((n, c, m))
    print(f"\nStep count table - {kind} data")
    print(f"{'n':>6} {'comparisons':>12} {'moves':>10}")
    for n, c, m in rows:
        print(f"{n:>6} {c:>12} {m:>10}")
    return rows


def plot_all(tables):
    plt.figure(figsize=(7, 4.5))
    for kind, marker in (("random", "o-"), ("sorted", "s-"), ("descending", "^--")):
        if kind in tables:
            plt.plot(SIZES, [r[1] for r in tables[kind]], marker, label=f"{kind} data")
    plt.xlabel("n"); plt.ylabel("Comparisons")
    plt.title("Q2: Merge sort comparisons vs n")
    plt.grid(True, alpha=0.3); plt.legend()
    plt.tight_layout(); plt.savefig("q2_plot.png", dpi=150)
    print("Saved plot to q2_plot.png")


MENU = """
===== Merge Sort Analysis =====
1. Generate n random numbers into an array
2. Display the array
3. Sort in ascending order (Merge Sort)
4. Sort in descending order (Insertion Sort)
5. Step count table - random data
6. Step count table - already sorted data
7. Step count table - descending sorted data
8. Plot comparisons vs n (options 5, 6, 7)
0. Exit
Choice: """


def main():
    arr, tables = [], {}
    while True:
        try:
            choice = input(MENU).strip()
        except EOFError:
            break
        if choice == "1":
            n = int(input("Enter n: "))
            arr = [random.randint(0, 1000) for _ in range(n)]
            print(f"Generated {n} random numbers.")
        elif choice == "2":
            print(arr if arr else "Array is empty. Use option 1 first.")
        elif choice == "3":
            if not arr: print("Array is empty. Use option 1 first."); continue
            arr, c, m = merge_sort(arr)
            print(f"Sorted ascending. Comparisons = {c}, moves = {m}")
        elif choice == "4":
            if not arr: print("Array is empty. Use option 1 first."); continue
            arr = insertion_sort_desc(arr)
            print("Sorted descending.")
        elif choice == "5":
            tables["random"] = step_table("random")
        elif choice == "6":
            tables["sorted"] = step_table("sorted")
        elif choice == "7":
            tables["descending"] = step_table("descending")
        elif choice == "8":
            if len(tables) < 3:
                print("Run options 5, 6 and 7 first.")
            else:
                plot_all(tables)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
