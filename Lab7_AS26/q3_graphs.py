"""Lab 7, Q3: Dijkstra, Kruskal, Prim."""
import heapq
import random
import statistics
import sys
import time

INF = float("inf")


# ---------- reading ---------------------------------------------------------
def read_graph(path):
    """First line: V E.  Then E lines: u v w.  '#' starts a comment."""
    lines = [l.split("#")[0].strip() for l in open(path)]
    lines = [l for l in lines if l]
    V, E = map(int, lines[0].split())
    edges = [tuple(map(int, l.split())) for l in lines[1:1 + E]]
    return V, edges


def adjacency(V, edges, directed=True):
    adj = [[] for _ in range(V)]
    for u, v, w in edges:
        adj[u].append((v, w))
        if not directed:
            adj[v].append((u, w))
    return adj


# ---------- Q3.1 Dijkstra (binary heap) -------------------------------------
def dijkstra(V, adj, src):
    """Textbook Dijkstra: once a vertex is popped its distance is final."""
    dist = [INF] * V
    parent = [None] * V
    done = [False] * V
    dist[src] = 0
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if done[u]:
            continue
        done[u] = True
        for v, w in adj[u]:
            if not done[v] and d + w < dist[v]:
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, parent


def path_to(parent, v):
    p = []
    while v is not None:
        p.append(v)
        v = parent[v]
    return p[::-1]


def bellman_ford(V, edges, src):
    dist = [INF] * V
    dist[src] = 0
    for _ in range(V - 1):
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


# ---------- Q3.2 Kruskal and Prim -------------------------------------------
class DSU:
    def __init__(self, n):
        self.p = list(range(n))
        self.size = [1] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]          # path halving
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.p[b] = a
        self.size[a] += self.size[b]
        return True


def kruskal(V, edges):
    dsu, total, tree = DSU(V), 0, []
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if dsu.union(u, v):
            total += w
            tree.append((u, v, w))
            if len(tree) == V - 1:
                break
    return total, tree


def prim(V, adj, start=0):
    seen = [False] * V
    heap = [(0, start, -1)]
    total, tree = 0, []
    while heap:
        w, u, p = heapq.heappop(heap)
        if seen[u]:
            continue
        seen[u] = True
        total += w
        if p >= 0:
            tree.append((p, u, w))
        for v, wt in adj[u]:
            if not seen[v]:
                heapq.heappush(heap, (wt, v, u))
    return total, tree


def prim_array(V, adj, start=0):
    """Prim without a heap: scan an array for the cheapest vertex, O(V^2 + E)."""
    key = [INF] * V
    seen = [False] * V
    key[start] = 0
    total = 0
    for _ in range(V):
        u, best = -1, INF
        for i in range(V):
            if not seen[i] and key[i] < best:
                u, best = i, key[i]
        seen[u] = True
        total += best
        for v, w in adj[u]:
            if not seen[v] and w < key[v]:
                key[v] = w
    return total


def random_connected(rng, V, E, wmax=1000):
    """Random spanning tree first (so it is connected), then extra distinct edges."""
    edges, used = [], set()
    order = list(range(V))
    rng.shuffle(order)
    for i in range(1, V):
        u, v = order[i], order[rng.randrange(i)]
        used.add((min(u, v), max(u, v)))
        edges.append((u, v, rng.randint(1, wmax)))
    while len(edges) < E:
        u, v = rng.randrange(V), rng.randrange(V)
        key = (min(u, v), max(u, v))
        if u != v and key not in used:
            used.add(key)
            edges.append((u, v, rng.randint(1, wmax)))
    return edges


def best_time(fn, repeats=5):
    ts = []
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t)
    return min(ts)


if __name__ == "__main__":
    rng = random.Random(11)

    # Q3.1
    V, edges = read_graph("data/graph.txt")
    dist, parent = dijkstra(V, adjacency(V, edges), 0)
    print("Q3.1 Dijkstra from vertex 0 (data/graph.txt)")
    for v in range(V):
        print(f"     to {v}: distance {dist[v]:>3}   path {' -> '.join(map(str, path_to(parent, v)))}")
    assert dist == bellman_ford(V, edges, 0)
    n_ok = 0
    for _ in range(500):                       # also check on random graphs
        Vr = rng.randint(2, 30)
        er = [(rng.randrange(Vr), rng.randrange(Vr), rng.randint(0, 50)) for _ in range(rng.randint(1, 80))]
        n_ok += dijkstra(Vr, adjacency(Vr, er), 0)[0] == bellman_ford(Vr, er, 0)
    print(f"     matches Bellman-Ford on {n_ok}/500 random graphs with non-negative weights")

    # Q3.3
    same = 0
    for _ in range(300):
        Vr = rng.randint(2, 60)
        Er = rng.randint(Vr - 1, min(Vr * (Vr - 1) // 2, 4 * Vr))
        e = random_connected(rng, Vr, Er)
        a, _t = kruskal(Vr, e)
        b, _t2 = prim(Vr, adjacency(Vr, e, directed=False))
        same += a == b
    print(f"\nQ3.3 Kruskal total == Prim total on {same}/300 random connected graphs")

    # Q3.4
    print("\nQ3.4 timing (ms, best of 5), V = 1000")
    print(f"     {'graph':8s} {'E':>8} {'Kruskal':>9} {'Prim(heap)':>9} {'Prim(array)':>10}")
    V = 1000
    timing = {}
    for name, E in [("sparse", 3 * V), ("dense", V * V // 4)]:
        e = random_connected(rng, V, E)
        adj = adjacency(V, e, directed=False)
        tk = best_time(lambda: kruskal(V, e)) * 1000
        tp = best_time(lambda: prim(V, adj)) * 1000
        ta = best_time(lambda: prim_array(V, adj)) * 1000
        assert kruskal(V, e)[0] == prim(V, adj)[0] == prim_array(V, adj)
        timing[name] = (E, tk, tp, ta)
        print(f"     {name:8s} {E:>8} {tk:>9.2f} {tp:>9.2f} {ta:>10.2f}")
    # time the sort and union-find parts separately for Kruskal (explains the result)
    e = random_connected(rng, V, V * V // 4)
    t_sort = best_time(lambda: sorted(e, key=lambda x: x[2])) * 1000
    print(f"     (dense: sorting the edges alone takes {t_sort:.2f} ms)")
    pushes = []
    heap_adj = adjacency(V, e, directed=False)
    print(f"     (dense: Prim(heap) can push up to 2E = {2 * len(e)} entries; Kruskal stops after V-1 = {V - 1} tree edges)")

    # Q3.5
    print("\nQ3.5 Dijkstra with one negative edge")
    neg = [(0, 1, 1), (1, 2, 1), (0, 3, 2), (3, 1, -5)]
    print("     edges (u, v, w):", neg, " source 0")
    d, p = dijkstra(4, adjacency(4, neg), 0)
    true = bellman_ford(4, neg, 0)
    print("     Dijkstra     :", d)
    print("     Bellman-Ford :", true, "(correct)")
