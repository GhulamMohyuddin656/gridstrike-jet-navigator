import math

from model import MOVES, DESTROY_ENERGY, DESTROY_COST, BONUS_ENERGY, PENALTY_COST
from model import START, START_ENERGY, SIZE
from gui.sprites import ANGLES


def center(x, y, cell):
    cx = (x - 1) * cell + cell / 2
    cy = (SIZE - y) * cell + cell / 2
    return cx, cy


class Player:
    TICK = 40

    def __init__(self, canvas, bank, cell, on_event=None, on_stats=None, on_done=None):
        self.canvas = canvas
        self.bank = bank
        self.cell = cell
        self.on_event = on_event
        self.on_stats = on_stats
        self.on_done = on_done
        self.speed = 2
        self.token = 0
        self.jet_id = None
        self.busy = False
        self.reset()

    def reset(self, show_jet=True):
        self.token += 1
        self.queue = []
        self.gen = None
        self.busy = False
        self.t = 0
        self.moves = 0
        self.dir = "U"
        self.gx, self.gy = START
        self.energy = START_ENERGY
        self.cost = 0
        self.canvas.delete("jet")
        self.canvas.delete("fx")
        self.canvas.delete("trail")
        self.jet_id = None
        self.px, self.py = center(START[0], START[1], self.cell)
        if show_jet:
            self.jet_id = self.canvas.create_image(
                self.px, self.py, image=self.bank.jets[self.dir][0], tags="jet")
            self._tick(self.token)
        self._stats()

    def play(self, actions):
        self.reset()
        self.queue = list(actions)

    def enqueue(self, actions):
        self.queue.extend(actions)

    def _stats(self):
        if self.on_stats:
            self.on_stats(self.energy, self.cost, self.moves, self.busy)

    def _tick(self, token):
        if token != self.token or self.jet_id is None:
            return
        self.t += 1
        if self.gen is None:
            if self.queue:
                self.busy = True
                self.gen = self._run(self.queue.pop(0))
            elif self.busy:
                self.busy = False
                self._stats()
                if self.on_done:
                    self.on_done()
        if self.gen is not None:
            try:
                next(self.gen)
            except StopIteration:
                self.gen = None
        frame = self.t % 8
        self.canvas.itemconfig(self.jet_id, image=self.bank.jets[self.dir][frame])
        self.canvas.tag_raise("jet")
        self.canvas.tag_raise("fx")
        self.canvas.after(self.TICK, self._tick, token)

    def _run(self, action):
        kind, name, cell = action
        if kind == "move":
            return self._move(name, cell)
        if kind == "destroy":
            return self._destroy(name, cell)
        if kind == "bonus":
            return self._bonus()
        return self._penalty()

    def _move(self, name, cell):
        self.dir = name
        tx, ty = center(cell[0], cell[1], self.cell)
        sx, sy = self.px, self.py
        steps = max(4, 16 // self.speed)
        for i in range(1, steps + 1):
            t = i / steps
            self.px = sx + (tx - sx) * t
            self.py = sy + (ty - sy) * t
            self.canvas.coords(self.jet_id, self.px, self.py)
            yield
        self.gx, self.gy = cell
        self.canvas.create_line(sx, sy, tx, ty, fill="#ffd54a", width=3,
                                capstyle="round", tags="trail")
        self.canvas.tag_lower("trail", "jet")
        self.cost += MOVES[name][2]
        self.moves += 1
        self._stats()

    def _destroy(self, name, cell):
        self.dir = name
        theta = ANGLES[name]
        R = 0.43 * self.bank.J
        nose_x = self.px + R * math.cos(math.radians(theta))
        nose_y = self.py - R * math.sin(math.radians(theta))
        step = max(1, self.speed)

        mz = self.bank.muzzle(theta)
        mid = self.canvas.create_image(nose_x, nose_y, image=mz[0], tags="fx")
        for f in mz[::step]:
            self.canvas.itemconfig(mid, image=f)
            yield
        self.canvas.delete(mid)

        bl = self.bank.bullet(theta)
        tx, ty = center(cell[0], cell[1], self.cell)
        bid = self.canvas.create_image(nose_x, nose_y, image=bl[0], tags="fx")
        bx, by = nose_x, nose_y
        SPEED = 7 * self.speed
        k = 0
        while True:
            dx, dy = tx - bx, ty - by
            dist = math.hypot(dx, dy)
            if dist <= SPEED:
                break
            bx += dx / dist * SPEED
            by += dy / dist * SPEED
            self.canvas.coords(bid, bx, by)
            self.canvas.itemconfig(bid, image=bl[k % 8])
            k += 1
            yield
        self.canvas.delete(bid)

        ex = self.canvas.create_image(tx, ty, image=self.bank.explosion[0], tags="fx")
        changed = False
        for i in range(0, 8, step):
            self.canvas.itemconfig(ex, image=self.bank.explosion[i])
            if i >= 2 and not changed:
                changed = True
                if self.on_event:
                    self.on_event("destroy", cell)
            yield
        if not changed and self.on_event:
            self.on_event("destroy", cell)
        self.canvas.delete(ex)

        self.energy -= DESTROY_ENERGY
        self.cost += DESTROY_COST
        self._stats()

    def _aura(self, frames):
        aid = self.canvas.create_image(self.px, self.py, image=frames[0], tags="fx")
        for f in frames[::max(1, self.speed)]:
            self.canvas.itemconfig(aid, image=f)
            self.canvas.coords(aid, self.px, self.py)
            yield
        self.canvas.delete(aid)

    def _bonus(self):
        yield from self._aura(self.bank.powerup)
        self.energy += BONUS_ENERGY
        self._stats()

    def _penalty(self):
        yield from self._aura(self.bank.penalty)
        self.cost += PENALTY_COST
        self._stats()