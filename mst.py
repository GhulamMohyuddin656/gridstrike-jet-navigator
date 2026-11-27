"""Prim aur Kruskal (Q2). Graph undirected hai: har non-orange cell ek vertex."""
from structures import merge_sort, UnionFind
from model import SIZE, START

SQRT2 = 1.4142                 

EDGE_DIRS = [(1, 0, 1.0), (0, 1, 1.0), (1, 1, SQRT2), (-1, 1, SQRT2)]


def build_graph(grid):
    vertices = []
    for y in range(1, SIZE + 1):
        for x in range(1, SIZE + 1):
            if grid[(x, y)] != "O":          
                vertices.append((x, y))
    edges = []
    adj = {}
    for v in vertices:
        adj[v] = []
    for v in vertices:
        for dx, dy, w in EDGE_DIRS:
            u = (v[0] + dx, v[1] + dy)
            if u in adj:
                edges.append((w, v, u))
                adj[v].append((w, u))
                adj[u].append((w, v))
    return vertices, edges, adj


def prim(vertices, adj):
    visited = set()
    selected = []
    total = 0.0
    components = 0
    starts = [START] + vertices
    for s in starts:
        if s in visited:
            continue
        components += 1
        visited.add(s)
        cand = []
        for e in adj[s]:
            cand.append((e[0], s, e[1]))
        while len(cand) > 0:
            best = 0
            for i in range(1, len(cand)):
                if cand[i][0] < cand[best][0]:
                    best = i
            w, a, b = cand[best]
            cand[best] = cand[len(cand) - 1]
            cand.pop()
            if b in visited:
                continue
            visited.add(b)
            selected.append((w, a, b))
            total += w
            for e in adj[b]:
                if e[1] not in visited:
                    cand.append((e[0], b, e[1]))
    return selected, total, components


def kruskal(vertices, edges):
    sorted_edges = merge_sort(edges)
    uf = UnionFind()
    selected = []
    total = 0.0
    for w, a, b in sorted_edges:
        if uf.union(a, b):
            selected.append((w, a, b))
            total += w
    components = len(vertices) - len(selected)
    return sorted_edges, selected, total, components


def edge_key(e):
    a = e[1]
    b = e[2]
    if a < b:
        return (a, b)
    return (b, a)


def show_prim(vertices, edges, selected, total, components, limit=30):
    print("=" * 70)
    print("PRIM'S ALGORITHM")
    print("=" * 70)
    print("Vertices considered :", len(vertices))
    print("Edges in graph      :", len(edges))
    print("Selected edges (%d) , first %d in order:" % (len(selected), limit))
    for e in selected[:limit]:
        print("   %s -- %s   w=%.4f" % (e[1], e[2], e[0]))
    print("Total MST weight    : %.4f" % total)
    print("Single connected component:", components == 1)
    if components > 1:
        print("Graph is disconnected -> minimum spanning FOREST with %d components" % components)


def show_kruskal(vertices, sorted_edges, selected, total, components, limit=30):
    print("=" * 70)
    print("KRUSKAL'S ALGORITHM")
    print("=" * 70)
    print("Vertices:", len(vertices), " Edges generated and sorted:", len(sorted_edges))
    print("First %d sorted edges:" % limit)
    for e in sorted_edges[:limit]:
        print("   %s -- %s   w=%.4f" % (e[1], e[2], e[0]))
    print("Selected edges (%d), first %d in order:" % (len(selected), limit))
    for e in selected[:limit]:
        print("   %s -- %s   w=%.4f" % (e[1], e[2], e[0]))
    print("Total MST weight    : %.4f" % total)
    print("Components          :", components)
    if components > 1:
        print("Graph is disconnected -> minimum spanning FOREST with %d components" % components)


def compare(p_sel, p_total, p_comp, k_sel, k_total, k_comp):
    print("=" * 70)
    print("PRIM vs KRUSKAL")
    print("=" * 70)
    diff = p_total - k_total
    if diff < 0:
        diff = -diff
    print("Total weights : %.4f vs %.4f  -> equal: %s" % (p_total, k_total, diff < 0.0001))
    print("Edge counts   : %d vs %d" % (len(p_sel), len(k_sel)))
    print("Components    : %d vs %d" % (p_comp, k_comp))
    ps = set()
    for e in p_sel:
        ps.add(edge_key(e))
    ks = set()
    for e in k_sel:
        ks.add(edge_key(e))
    print("Identical edge sets:", ps == ks, "(ties ki wajah se different ho sakte hain)")
    print("Edges only in Prim   :", len(ps - ks))
    print("Edges only in Kruskal:", len(ks - ps))