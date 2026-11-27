import os
import time
import tkinter as tk
import customtkinter as ctk

from model import load_grid, SIZE, START, GOAL, MOVES, DESTROY_ENERGY, inside, is_blue, State
from search import bfs, dfs_iterative, dfs_recursive
from mst import build_graph, prim, kruskal, edge_key
from gui.sprites import SpriteBank
from gui.player import Player, center

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 58
TILE_IDX = {"0": 0, "O": 1, "B": 2, "B+": 3, "B-": 4}
RUBBLE = 5

BFS_COLOR = "#26c6da"
DFS_COLOR = "#ba68c8"
PRIM_COLOR = "#2ee6a6"
KRUSKAL_COLOR = "#ff4fd8"
COMMON_COLOR = "#ffffff"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GridStrike - Jet Navigation Visualizer (BFS, DFS, Prim, Kruskal)")
        self.after(50, lambda: self.state("zoomed"))
        grid_path = os.path.join(BASE, "data", "grid.txt")
        if not os.path.exists(grid_path):
            grid_path = os.path.join(BASE, "grid.txt")
        self.grid_data = load_grid(grid_path)
        self.bank = SpriteBank(CELL)
        self.mode = "robot"
        self.token = 0
        self.speed = 2
        self.ft = 0
        self.tile_items = {}
        self.flag_ids = []
        self.manual_destroyed = set()
        self.manual_used = set()

        self._build_ui()
        self.player = Player(self.canvas, self.bank, CELL,
                             on_event=self.on_event, on_stats=self.on_stats,
                             on_done=self.on_done)
        self.clear_all("robot")
        self.flag_tick()
        self._bind_keys()

    def _build_ui(self):
        side = ctk.CTkFrame(self, width=230)
        side.pack(side="left", fill="y", padx=(8, 4), pady=8)

        ctk.CTkLabel(side, text="GridStrike",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(12, 0))
        ctk.CTkLabel(side, text="Jet Navigation Visualizer\n(BFS, DFS, Prim, Kruskal)",
                     font=ctk.CTkFont(size=11)).pack(pady=(0, 8))

        def btn(text, cmd, color=None):
            kw = {}
            if color:
                kw["fg_color"] = color
                kw["text_color"] = "#101010"
                kw["hover_color"] = color
            ctk.CTkButton(side, text=text, command=cmd, **kw).pack(fill="x", padx=14, pady=3)

        ctk.CTkLabel(side, text="Robot navigation (Q1)", anchor="w").pack(fill="x", padx=14, pady=(4, 0))
        btn("BFS", lambda: self.run_search(bfs, BFS_COLOR), BFS_COLOR)
        btn("DFS (Iterative)", lambda: self.run_search(dfs_iterative, DFS_COLOR), DFS_COLOR)
        btn("DFS (Recursive)", lambda: self.run_search(dfs_recursive, DFS_COLOR), DFS_COLOR)

        ctk.CTkLabel(side, text="Spanning tree (Q2)", anchor="w").pack(fill="x", padx=14, pady=(8, 0))
        btn("Prim", lambda: self.run_mst("prim"), PRIM_COLOR)
        btn("Kruskal", lambda: self.run_mst("kruskal"), KRUSKAL_COLOR)
        btn("Compare Prim vs Kruskal", self.compare_mst)

        btn("Reset", self.reset_all)

        self.trav_var = tk.IntVar(value=1)
        ctk.CTkSwitch(side, text="Show traversal order",
                      variable=self.trav_var).pack(padx=14, pady=(10, 2), anchor="w")

        self.manual_var = tk.IntVar(value=0)
        ctk.CTkSwitch(side, text="Manual Control (Arrows/Q/E)",
                      variable=self.manual_var,
                      command=self.toggle_manual).pack(padx=14, pady=(4, 6), anchor="w")

        ctk.CTkLabel(side, text="Animation speed", anchor="w").pack(fill="x", padx=14)
        self.slider = ctk.CTkSlider(side, from_=1, to=4, number_of_steps=3,
                                    command=self.set_speed)
        self.slider.set(2)
        self.slider.pack(fill="x", padx=14, pady=(0, 8))

        self.stat_labels = []
        for _ in range(4):
            lb = ctk.CTkLabel(side, text="", anchor="w", font=ctk.CTkFont(size=14, weight="bold"))
            lb.pack(fill="x", padx=14, pady=1)
            self.stat_labels.append(lb)

        self.canvas = tk.Canvas(self, width=SIZE * CELL, height=SIZE * CELL,
                                bg="#12141c", highlightthickness=0)
        self.canvas.pack(side="left", padx=4, pady=8)

        right = ctk.CTkFrame(self)
        right.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=8)
        ctk.CTkLabel(right, text="Output / Report log",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(8, 2))
        self.logbox = ctk.CTkTextbox(right, width=360, font=("Consolas", 11), wrap="none")
        self.logbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.logbox.configure(state="disabled")

    def _bind_keys(self):
        self.bind("<Up>", lambda e: self.manual_step("U"))
        self.bind("<Down>", lambda e: self.manual_step("D"))
        self.bind("<Left>", lambda e: self.manual_step("L"))
        self.bind("<Right>", lambda e: self.manual_step("R"))
        self.bind("<q>", lambda e: self.manual_step("UL"))
        self.bind("<Q>", lambda e: self.manual_step("UL"))
        self.bind("<e>", lambda e: self.manual_step("UR"))
        self.bind("<E>", lambda e: self.manual_step("UR"))

    def toggle_manual(self):
        if self.manual_var.get():
            if self.mode != "robot":
                self.clear_all("robot")
            self.stat_labels[3].configure(text="Manual: Arrows / Q / E")
        else:
            self.stat_labels[3].configure(text="Ready")

    def manual_step(self, name):
        if not self.manual_var.get() or self.mode != "robot" or self.player.busy:
            return
        dx, dy, _ = MOVES[name]
        nx = self.player.gx + dx
        ny = self.player.gy + dy
        if not inside(nx, ny):
            return
        cell = self.grid_data[(nx, ny)]
        if cell == "O":
            return
        actions = []
        if is_blue(cell) and (nx, ny) not in self.manual_destroyed:
            if self.player.energy < DESTROY_ENERGY:
                self.stat_labels[3].configure(text="Not enough energy!")
                return
            self.manual_destroyed.add((nx, ny))
            actions.append(("destroy", name, (nx, ny)))
        actions.append(("move", name, (nx, ny)))
        if cell == "B+" and (nx, ny) not in self.manual_used:
            self.manual_used.add((nx, ny))
            actions.append(("bonus", name, (nx, ny)))
        if cell == "B-" and (nx, ny) not in self.manual_used:
            self.manual_used.add((nx, ny))
            actions.append(("penalty", name, (nx, ny)))
        self.player.enqueue(actions)

    def set_speed(self, v):
        self.speed = int(round(v))
        self.player.speed = self.speed

    def log(self, text):
        self.logbox.configure(state="normal")
        self.logbox.delete("1.0", "end")
        self.logbox.insert("1.0", text)
        self.logbox.configure(state="disabled")

    def set_stats(self, a="", b="", c="", d=""):
        for lb, t in zip(self.stat_labels, (a, b, c, d)):
            lb.configure(text=t)

    def clear_all(self, mode):
        self.token += 1
        self.mode = mode
        self.manual_destroyed = set()
        self.manual_used = set()
        self.player.reset(show_jet=(mode == "robot"))
        c = self.canvas
        c.delete("tile", "flag", "ov", "mst", "vert")
        self.tile_items = {}
        self.flag_ids = []
        for (x, y), cell in self.grid_data.items():
            cx, cy = center(x, y, CELL)
            idx = TILE_IDX[cell]
            if mode == "mst" and idx >= 2:
                idx = 0
            self.tile_items[(x, y)] = c.create_image(cx, cy, image=self.bank.tiles[idx], tags="tile")
        if mode == "robot":
            sx, sy = center(START[0], START[1], CELL)
            gx, gy = center(GOAL[0], GOAL[1], CELL)
            self.flag_ids = [
                c.create_image(sx, sy, image=self.bank.flag_start[0], tags="flag"),
                c.create_image(gx, gy, image=self.bank.flag_end[0], tags="flag"),
            ]
            c.tag_lower("flag")
        c.tag_lower("tile")
        self.raise_top()
        if mode == "robot":
            status = "Manual: Arrows / Q / E" if self.manual_var.get() else "Ready"
            self.set_stats("Energy: 10", "Cost: 0", "Moves: 0", status)

    def raise_top(self):
        for tag in ("flag", "trail", "jet", "fx"):
            self.canvas.tag_raise(tag)

    def flag_tick(self):
        self.ft = (self.ft + 1) % 8
        if self.mode == "robot" and len(self.flag_ids) == 2:
            self.canvas.itemconfig(self.flag_ids[0], image=self.bank.flag_start[self.ft])
            self.canvas.itemconfig(self.flag_ids[1], image=self.bank.flag_end[self.ft])
        self.after(110, self.flag_tick)

    def reset_all(self):
        self.clear_all("robot")
        self.log("")

    def on_event(self, kind, cell):
        if kind == "destroy":
            self.canvas.itemconfig(self.tile_items[cell], image=self.bank.tiles[RUBBLE])

    def on_stats(self, energy, cost, moves, busy=False):
        status = "Running..." if busy else ("Manual: Arrows / Q / E" if self.manual_var.get() else "Ready")
        self.set_stats("Energy: %d" % energy, "Cost: %d" % cost, "Moves: %d" % moves, status)

    def on_done(self):
        if self.manual_var.get():
            if (self.player.gx, self.player.gy) == GOAL:
                self.stat_labels[3].configure(text="GOAL REACHED!")
            else:
                self.stat_labels[3].configure(text="Manual: Arrows / Q / E")
        else:
            self.stat_labels[3].configure(text="Finished")

    def run_search(self, fn, color):
        self.manual_var.set(0)
        self.clear_all("robot")
        token = self.token
        res = fn(self.grid_data)
        self.log(self.robot_log(res))
        if not res["reachable"]:
            self.set_stats("Goal NOT reachable", "", "", "")
            return
        self.set_stats("Energy: 10", "Cost: 0", "Moves: 0", "Traversal...")
        if self.trav_var.get():
            self.animate_traversal(res["order"], color, token,
                                   lambda: self.start_player(res, token))
        else:
            self.start_player(res, token)

    def start_player(self, res, token):
        if token != self.token:
            return
        self.player.speed = self.speed
        self.player.play(res["actions"])

    def animate_traversal(self, order, color, token, done, i=0, seen=None):
        if token != self.token:
            return
        if seen is None:
            seen = set()
        n = len(order)
        per = max(1, (n * self.speed) // 80)
        for k in range(i, min(i + per, n)):
            c = order[k]
            if c in seen:
                continue
            seen.add(c)
            x0 = (c[0] - 1) * CELL
            y0 = (SIZE - c[1]) * CELL
            self.canvas.create_rectangle(x0 + 3, y0 + 3, x0 + CELL - 3, y0 + CELL - 3,
                                         fill=color, outline="", stipple="gray50", tags="ov")
        self.raise_top()
        if i + per < n:
            self.after(30, self.animate_traversal, order, color, token, done, i + per, seen)
        else:
            self.after(400, done)

    def robot_log(self, res, limit=40):
        L = []
        L.append(res["name"])
        L.append("=" * 44)
        L.append("Goal reachable   : %s" % res["reachable"])
        L.append("States expanded  : %d" % len(res["order"]))
        L.append("Run time (s)     : %.4f" % res["seconds"])
        L.append("Traversal order (first %d):" % limit)
        L.append("  %s" % res["order"][:limit])
        if res["reachable"]:
            L.append("Path cells       : %d" % len(res["path"]))
            L.append("Total cost       : %s" % res["cost"])
            L.append("Remaining energy : %s" % res["energy"])
            L.append("Destroyed        : %s" % res["destroyed"])
            L.append("Actions:")
            n = 1
            for a in res["actions"]:
                L.append("  %3d. %s" % (n, State.describe(a)))
                n += 1
        return "\n".join(L)

    def draw_edge(self, a, b, color, width=3):
        ax, ay = center(a[0], a[1], CELL)
        bx, by = center(b[0], b[1], CELL)
        self.canvas.create_line(ax, ay, bx, by, fill=color, width=width,
                                capstyle="round", tags="mst")

    def draw_vertices(self, vertices):
        for v in vertices:
            cx, cy = center(v[0], v[1], CELL)
            self.canvas.create_oval(cx - 3, cy - 3, cx + 3, cy + 3,
                                    fill="#cfd8dc", outline="", tags="vert")

    def animate_edges(self, edges, color, token, i=0, acc=0.0):
        if token != self.token:
            return
        n = len(edges)
        per = max(1, self.speed * 2)
        j = min(i + per, n)
        for k in range(i, j):
            w, a, b = edges[k]
            self.draw_edge(a, b, color)
            acc += w
        status = "Running..." if j < n else "Finished"
        self.set_stats("MST edges: %d / %d" % (j, n), "Weight: %.4f" % acc, "", status)
        if j < n:
            self.after(30, self.animate_edges, edges, color, token, j, acc)

    def run_mst(self, which):
        self.manual_var.set(0)
        self.clear_all("mst")
        token = self.token
        t0 = time.perf_counter()
        vertices, edges, adj = build_graph(self.grid_data)
        L = []
        if which == "prim":
            sel, total, comp = prim(vertices, adj)
            color, name = PRIM_COLOR, "PRIM'S ALGORITHM"
            sorted_edges = None
        else:
            sorted_edges, sel, total, comp = kruskal(vertices, edges)
            color, name = KRUSKAL_COLOR, "KRUSKAL'S ALGORITHM"
        dt = time.perf_counter() - t0
        L.append(name)
        L.append("=" * 44)
        L.append("Vertices (non-orange) : %d" % len(vertices))
        L.append("Edges in graph        : %d" % len(edges))
        L.append("Edges selected        : %d" % len(sel))
        L.append("Total MST weight      : %.4f" % total)
        L.append("Components            : %d" % comp)
        L.append("Single component      : %s" % (comp == 1))
        if comp > 1:
            L.append("Disconnected -> minimum spanning FOREST (%d trees)" % comp)
        L.append("Run time (s)          : %.4f" % dt)
        if sorted_edges is not None:
            L.append("First 15 sorted edges:")
            for e in sorted_edges[:15]:
                L.append("  %s -- %s  w=%.4f" % (e[1], e[2], e[0]))
        L.append("Selected edges (first 40):")
        for e in sel[:40]:
            L.append("  %s -- %s  w=%.4f" % (e[1], e[2], e[0]))
        self.log("\n".join(L))
        self.draw_vertices(vertices)
        self.set_stats("MST edges: 0 / %d" % len(sel), "Weight: 0", "", "Running...")
        self.animate_edges(sel, color, token)

    def compare_mst(self):
        self.manual_var.set(0)
        self.clear_all("mst")
        vertices, edges, adj = build_graph(self.grid_data)
        p_sel, p_total, p_comp = prim(vertices, adj)
        s_edges, k_sel, k_total, k_comp = kruskal(vertices, edges)
        ps = {}
        for e in p_sel:
            ps[edge_key(e)] = e
        ks = {}
        for e in k_sel:
            ks[edge_key(e)] = e
        self.draw_vertices(vertices)
        common = 0
        for key in ps:
            if key in ks:
                common += 1
                self.draw_edge(key[0], key[1], COMMON_COLOR, 3)
            else:
                self.draw_edge(key[0], key[1], PRIM_COLOR, 3)
        for key in ks:
            if key not in ps:
                self.draw_edge(key[0], key[1], KRUSKAL_COLOR, 3)
        only_p = len(ps) - common
        only_k = len(ks) - common
        L = ["PRIM vs KRUSKAL", "=" * 44,
             "Total weight : %.4f vs %.4f" % (p_total, k_total),
             "Edge counts  : %d vs %d" % (len(p_sel), len(k_sel)),
             "Components   : %d vs %d" % (p_comp, k_comp),
             "Common edges : %d (white)" % common,
             "Only Prim    : %d (green)" % only_p,
             "Only Kruskal : %d (pink)" % only_k,
             "",
             "Dono ka total weight barabar hai (MST unique weight),",
             "lekin edge weights mein ties (1 aur 1.4142) hone ki wajah",
             "se tree alag ho sakta hai. Prim start vertex (7,1) se",
             "grow karta hai, Kruskal sorted-edge order follow karta hai."]
        self.log("\n".join(L))
        self.set_stats("Common: %d" % common, "Only Prim: %d" % only_p,
                       "Only Kruskal: %d" % only_k, "White=both Green=Prim Pink=Kruskal")


def run():
    App().mainloop()