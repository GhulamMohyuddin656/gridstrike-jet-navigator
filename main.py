import os

from model import load_grid
from search import bfs, dfs_iterative, dfs_recursive, show_result, save_result, compare_dfs
from mst import build_graph, prim, kruskal, show_prim, show_kruskal, compare
from gui.app import run


BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    grid = load_grid(os.path.join(BASE, "data", "grid.txt"))
    out_dir = os.path.join(BASE, "output")
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # ---- Q1: BFS aur DFS ----
    r_bfs = bfs(grid)
    show_result(r_bfs)
    save_result(r_bfs, os.path.join(out_dir, "bfs.txt"))

    r_it = dfs_iterative(grid)
    show_result(r_it)
    save_result(r_it, os.path.join(out_dir, "dfs_iterative.txt"))

    r_rec = dfs_recursive(grid)
    show_result(r_rec)
    save_result(r_rec, os.path.join(out_dir, "dfs_recursive.txt"))

    compare_dfs(r_it, r_rec)

    # ---- Q2: Prim aur Kruskal ----
    vertices, edges, adj = build_graph(grid)
    p_sel, p_total, p_comp = prim(vertices, adj)
    show_prim(vertices, edges, p_sel, p_total, p_comp)
    s_edges, k_sel, k_total, k_comp = kruskal(vertices, edges)
    show_kruskal(vertices, s_edges, k_sel, k_total, k_comp)
    compare(p_sel, p_total, p_comp, k_sel, k_total, k_comp)


if __name__ == "__main__":
    main()
    run()