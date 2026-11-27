import sys
import time
from structures import queue,stack
from model import START,GOAL,State

def make_result(name,goal_state,order,seconds):
    res={
        "name":name,
        "reachable": goal_state is not None,
        "order": order,
        "seconds": seconds,
        "actions": [],
        "path": [START],
        "cost": None,
        "energy": None,
        "destroyed": [],
    }
    if goal_state is not None:
        res["actions"] = State.build_path(goal_state)
        for a in res["actions"]:
            if a[0] == "move":
                res["path"].append(a[2])
            if a[0] == "destroy":
                res["destroyed"].append(a[2])
        res["cost"] = goal_state.cost
        res["energy"] = goal_state.energy
    return res
def bfs(grid):
    t0 = time.perf_counter()
    start = State.make_start()
    q = queue()
    q.push(start)
    visited = set()
    visited.add(start.key())
    order = []
    found = None
    while not q.is_empty():
        cur = q.pop()
        order.append((cur.x, cur.y))
        if (cur.x, cur.y) == GOAL:
            found = cur
            break
        for nxt in State.successors(cur, grid):
            if nxt.key() not in visited:
                visited.add(nxt.key())
                q.push(nxt)
    return make_result("BFS", found, order, time.perf_counter() - t0)


def dfs_iterative(grid):
    t0 = time.perf_counter()
    s = stack()
    s.push(State.make_start())
    visited = set()
    order = []
    found = None
    while not s.is_empty():
        cur = s.pop()
        k = cur.key()
        if k in visited:
            continue
        visited.add(k)
        order.append((cur.x, cur.y))
        if (cur.x, cur.y) == GOAL:
            found = cur
            break
        children = State.successors(cur, grid)
        i = len(children) - 1
        while i >= 0:
            if children[i].key() not in visited:
                s.push(children[i])
            i -= 1
    return make_result("DFS iterative", found, order, time.perf_counter() - t0)


def dfs_recursive(grid):
    sys.setrecursionlimit(1000000)
    t0 = time.perf_counter()
    visited = set()
    order = []
    found = [None]                       

    def visit(cur):
        visited.add(cur.key())
        order.append((cur.x, cur.y))
        if (cur.x, cur.y) == GOAL:
            found[0] = cur
            return True
        for child in State.successors(cur, grid):
            if child.key() not in visited:
                if visit(child):
                    return True
        return False

    visit(State.make_start())
    return make_result("DFS recursive", found[0], order, time.perf_counter() - t0)


def show_result(res, limit=40):
    print("=" * 70)
    print(res["name"])
    print("=" * 70)
    print("Goal reachable      :", res["reachable"])
    print("States expanded     : %d" % len(res["order"]))
    print("Traversal order     : first %d cells -> %s" % (limit, res["order"][:limit]))
    print("Run time (seconds)  : %.4f" % res["seconds"])
    if not res["reachable"]:
        return
    print("Path (cells)        : %d cells" % len(res["path"]))
    print("   ", res["path"])
    print("Total navigation cost:", res["cost"])
    print("Remaining energy    :", res["energy"])
    print("Destroyed obstacles :", res["destroyed"])
    print("Actions:")
    n = 1
    for a in res["actions"]:
        print("  %3d. %s" % (n, State.describe(a)))
        n += 1


def save_result(res, filename):
    f = open(filename, "w")
    f.write(res["name"] + "\n")
    f.write("Goal reachable: %s\n" % res["reachable"])
    f.write("Traversal order (%d states):\n%s\n" % (len(res["order"]), res["order"]))
    if res["reachable"]:
        f.write("Path: %s\n" % res["path"])
        f.write("Total cost: %s\nRemaining energy: %s\n" % (res["cost"], res["energy"]))
        f.write("Destroyed: %s\nActions:\n" % res["destroyed"])
        for a in res["actions"]:
            f.write("  " + State.describe(a) + "\n")
    f.close()


def compare_dfs(a, b):
    print("=" * 70)
    print("DFS comparison: iterative vs recursive")
    print("=" * 70)
    print("Same traversal order :", a["order"] == b["order"])
    print("Same path            :", a["path"] == b["path"])
    print("Cost      : %s vs %s" % (a["cost"], b["cost"]))
    print("Energy    : %s vs %s" % (a["energy"], b["energy"]))
    print("Path length: %d vs %d" % (len(a["path"]), len(b["path"])))
    print("States expanded: %d vs %d" % (len(a["order"]), len(b["order"])))