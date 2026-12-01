"""Lab 7, Q2: Huffman coding."""
import heapq
import itertools
import math
import sys
from collections import Counter


class Node:
    __slots__ = ("ch", "freq", "left", "right")

    def __init__(self, ch, freq, left=None, right=None):
        self.ch, self.freq, self.left, self.right = ch, freq, left, right


def build_tree(text):
    freq = Counter(text)
    tie = itertools.count()                   # tie-breaker so heapq never compares Nodes
    heap = [(f, next(tie), Node(c, f)) for c, f in freq.items()]
    heapq.heapify(heap)
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap)
        f2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, next(tie), Node(None, f1 + f2, a, b)))
    return heap[0][2], freq


def code_table(root):
    table = {}
    stack = [(root, "")]
    while stack:                               # iterative: no deep recursion
        node, code = stack.pop()
        if node.ch is not None:
            table[node.ch] = code or "0"       # text with a single distinct character
        else:
            stack.append((node.right, code + "1"))
            stack.append((node.left, code + "0"))
    return table


def encode(text, table):
    return "".join(table[c] for c in text)


def decode(bits, root):
    out = []
    if root.ch is not None:                    # single distinct character
        return root.ch * len(bits)
    node = root
    for b in bits:
        node = node.left if b == "0" else node.right
        if node.ch is not None:
            out.append(node.ch)
            node = root
    return "".join(out)


def show_table(table, freq, limit=None):
    rows = sorted(table.items(), key=lambda kv: (len(kv[1]), kv[0]))
    print(f"  {'char':>6} {'freq':>7} {'code length':>11}  code")
    for ch, code in rows[:limit]:
        print(f"  {ch!r:>6} {freq[ch]:>7} {len(code):>11}  {code}")
    if limit and len(rows) > limit:
        print(f"  ... ({len(rows) - limit} more characters)")


def run(path, show=None):
    text = open(path, encoding="utf-8").read()
    root, freq = build_tree(text)
    table = code_table(root)
    bits = encode(text, table)
    ok = decode(bits, root) == text
    n = len(text)
    entropy = -sum(f / n * math.log2(f / n) for f in freq.values())
    return dict(path=path, n=n, distinct=len(freq), bits=len(bits), fixed=8 * n,
                ratio=len(bits) / (8 * n), avg=len(bits) / n, entropy=entropy,
                ok=ok, table=table, freq=freq)


if __name__ == "__main__":
    files = ["data/english_license.txt", "data/python_code.txt", "data/transactions.txt"]
    results = []
    for f in files:
        r = run(f)
        results.append(r)
        print(f"\n=== {f} ===")
        print(f"characters: {r['n']}   distinct: {r['distinct']}")
        show_table(r["table"], r["freq"], limit=12 if r["distinct"] > 12 else None)
        print(f"decoded text equals original: {r['ok']}")
    # one tiny example with the whole table, easy to check by hand
    r = run("data/tiny.txt")
    print("\n=== data/tiny.txt (whole table) ===")
    print(repr(open("data/tiny.txt").read()))
    show_table(r["table"], r["freq"])
    print("decoded OK:", r["ok"], "  bits:", r["bits"], "vs fixed:", r["fixed"])
    results.append(r)

    print("\nSUMMARY")
    print(f"{'file':28s} {'chars':>7} {'8-bit bits':>11} {'huffman bits':>13} {'ratio':>7} {'avg bits/char':>14} {'entropy':>8} ok")
    for r in results:
        print(f"{r['path']:28s} {r['n']:>7} {r['fixed']:>11} {r['bits']:>13} "
              f"{r['ratio']:>7.3f} {r['avg']:>14.3f} {r['entropy']:>8.3f} {r['ok']}")
