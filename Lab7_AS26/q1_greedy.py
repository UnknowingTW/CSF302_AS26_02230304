"""Lab 7, Q1: activity selection and knapsack."""
import random
import sys


# ---------- Q1.1 / Q1.2: activity selection ---------------------------------
def read_activities(path):
    acts = []
    for line in open(path):
        line = line.split("#")[0].strip()
        if line:
            s, f = line.split()[:2]
            acts.append((int(s), int(f)))
    return acts


def select(acts, key):
    """Sort by `key`, then take every activity that does not overlap the last one taken."""
    chosen, last_finish = [], float("-inf")
    for s, f in sorted(acts, key=key):
        if s >= last_finish:
            chosen.append((s, f))
            last_finish = f
    return chosen


def earliest_finish(acts): return select(acts, lambda a: (a[1], a[0]))
def earliest_start(acts):  return select(acts, lambda a: (a[0], a[1]))
def shortest(acts):        return select(acts, lambda a: (a[1] - a[0], a[0]))


def random_acts(rng, n=6, span=12):
    out = []
    for _ in range(n):
        s = rng.randint(0, span - 1)
        out.append((s, rng.randint(s + 1, span)))
    return out


def find_counterexample(rule, rng, tries=100000):
    """Smallest random input where `rule` picks fewer activities than earliest finish."""
    best = None
    for _ in range(tries):
        a = random_acts(rng, rng.randint(3, 6))
        if len(rule(a)) < len(earliest_finish(a)):
            if best is None or len(a) < len(best):
                best = a
                if len(best) == 3:
                    break
    return best


# ---------- Q1.3: fractional knapsack ---------------------------------------
def fractional_knapsack(items, cap):
    """items = [(value, weight)].  Returns (total value, [(index, fraction)])."""
    order = sorted(range(len(items)), key=lambda i: items[i][0] / items[i][1], reverse=True)
    total, taken = 0.0, []
    for i in order:
        v, w = items[i]
        if cap <= 0:
            break
        frac = min(1.0, cap / w)
        total += v * frac
        taken.append((i, frac))
        cap -= w * frac
    return total, taken


# ---------- Q1.4: 0/1 knapsack, greedy vs DP --------------------------------
def greedy_01(items, cap):
    """Same rule (best ratio first) but items cannot be split: take it only if it fits."""
    total = 0
    for i in sorted(range(len(items)), key=lambda i: items[i][0] / items[i][1], reverse=True):
        v, w = items[i]
        if w <= cap:
            cap -= w
            total += v
    return total


def dp_01(items, cap):
    best = [0] * (cap + 1)
    for v, w in items:
        for c in range(cap, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    return best[cap]


def worst_ratio(rng, trials=200000):
    worst, worst_case = 1.0, None
    for _ in range(trials):
        n = rng.randint(2, 6)
        cap = rng.randint(5, 30)
        items = [(rng.randint(1, 30), rng.randint(1, cap)) for _ in range(n)]
        opt = dp_01(items, cap)
        if opt == 0:
            continue
        r = greedy_01(items, cap) / opt
        if r < worst:
            worst, worst_case = r, (items, cap)
    return worst, worst_case


if __name__ == "__main__":
    rng = random.Random(7)
    acts = read_activities("data/activities.txt")
    print("Q1.1 input :", acts)
    print("     earliest finish picks:", earliest_finish(acts))
    print("     earliest start  picks:", earliest_start(acts))
    print("     shortest        picks:", shortest(acts))

    for name, rule in [("earliest start", earliest_start), ("shortest duration", shortest)]:
        a = find_counterexample(rule, rng)
        print(f"\nQ1.2 {name}: counterexample {a}")
        print(f"     {name:17s} -> {len(rule(a))} activity: {rule(a)}")
        print(f"     earliest finish   -> {len(earliest_finish(a))} activities: {earliest_finish(a)}")

    # check earliest finish is never beaten by the other rules on many inputs
    bad = sum(len(earliest_finish(a)) < max(len(earliest_start(a)), len(shortest(a)))
              for a in (random_acts(rng, rng.randint(1, 12), 30) for _ in range(20000)))
    print("\n     inputs (of 20000) where earliest finish lost to another rule:", bad)

    items = [(60, 10), (100, 20), (120, 30)]
    v, taken = fractional_knapsack(items, 50)
    print("\nQ1.3 items (value, weight) =", items, "capacity 50")
    print(f"     fractional knapsack value = {v}  taken (index, fraction) = {taken}")

    worst, case = worst_ratio(rng)
    print(f"\nQ1.4 worst greedy/optimal ratio over 200000 random inputs = {worst:.3f}")
    print("     input (items as (value, weight)), capacity:", case)
    print("     greedy =", greedy_01(*case), " optimal =", dp_01(*case))
    # hand-made family showing it can be arbitrarily bad
    for W in (10, 100, 1000):
        it = [(2, 1), (2 * W - 1, W)]          # ratios 2.0 and just under 2
        print(f"     hand-made, capacity {W}: greedy={greedy_01(it, W)}  optimal={dp_01(it, W)}"
              f"  ratio={greedy_01(it, W) / dp_01(it, W):.3f}")
