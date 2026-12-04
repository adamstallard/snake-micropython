# SNAKE DUEL for PythonExtra (fx-9750GIII / fx-9860GIII)
# You vs a CPU snake. Highest score when the clock hits 0:00 wins.
# Menu: UP/DOWN choose, LEFT/RIGHT change, EXE start, EXIT quit.
# Game: arrows or 8/4/6/2 steer, EXIT pauses.
from gint import *
from random import randint
try:
    from time import ticks_ms
    def now():
        return ticks_ms()
except ImportError:
    from time import monotonic
    def now():
        return int(monotonic() * 1000)

TOP = 9            # field starts below the score line
FW, FH = 126, 54   # field size in pixels inside the border
DX = (1, 0, -1, 0) # right, down, left, up
DY = (0, 1, 0, -1)
# arrows, or the number pad: 6 right, 2 down, 4 left, 8 up
ARROWS = {KEY_RIGHT: 0, KEY_DOWN: 1, KEY_LEFT: 2, KEY_UP: 3,
          KEY_6: 0, KEY_2: 1, KEY_4: 2, KEY_8: 3}
KEYS = ((KEY_RIGHT, KEY_6), (KEY_DOWN, KEY_2), (KEY_LEFT, KEY_4), (KEY_UP, KEY_8))
EMPTY, YOU, CPU, FRUIT = 0, 1, 2, 3
SMART = (0, 60, 70, 80, 90, 100)   # AI level -> % chance of a smart move

# menu: (label, key, allowed values)
OPTS = (("BLOCK", "blk", (2, 3, 4)),
        ("SPEED", "speed", tuple(range(1, 17))),
        ("FRUIT", "fruit", (1, 2, 3, 4, 5)),
        ("AI", "ai", (1, 2, 3, 4, 5)),
        ("TIME", "time", (30, 60, 90, 120, 180)))


def fmt(key, v):
    if key == "blk":
        return str(v) + "x" + str(v)
    if key == "speed":
        return str(v) + "/s"
    if key == "ai":
        return str(v) + "/5"
    if key == "time":
        return str(v) + "s"
    return str(v)


class Snake:
    def __init__(self, who):
        self.who = who
        self.score = 0
        self.body = []    # tail ... head
        self.dir = 0
        self.turns = []


class Duel:
    def __init__(self, cfg):
        self.cfg = cfg
        b = self.b = cfg["blk"]
        self.cols = FW // b
        self.rows = FH // b
        self.ox = 1 + (FW - self.cols * b) // 2
        self.oy = TOP + (FH - self.rows * b) // 2
        self.grid = bytearray(self.cols * self.rows)
        self.fruits = []
        self.you = Snake(YOU)
        self.cpu = Snake(CPU)
        self.left = cfg["time"] * 1000
        self.frame()
        self.spawn(self.you)
        self.spawn(self.cpu)
        self.refill()
        self.hud()
        dupdate()

    # ---- drawing ----
    def frame(self):
        dclear(C_WHITE)
        drect_border(0, TOP - 1, 127, 63, C_WHITE, 1, C_BLACK)

    def at(self, x, y):
        if x < 0 or y < 0 or x >= self.cols or y >= self.rows:
            return -1
        return self.grid[y * self.cols + x]

    def cell(self, x, y, kind):
        self.grid[y * self.cols + x] = kind
        b = self.b
        px = self.ox + x * b
        py = self.oy + y * b
        drect(px, py, px + b - 1, py + b - 1, C_WHITE)
        if kind == YOU:
            g = 1 if b > 2 else 0
            drect(px, py, px + b - 1 - g, py + b - 1 - g, C_BLACK)
        elif kind == CPU:
            # x pattern: corners and centre of a 3x3 (diagonal at 2x2)
            if b == 2:
                dpixel(px, py, C_BLACK)
                dpixel(px + 1, py + 1, C_BLACK)
            else:
                for i, j in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)):
                    dpixel(px + i, py + j, C_BLACK)
        elif kind == FRUIT:
            if b == 2:
                dpixel(px, py, C_BLACK)
            elif b == 3:
                drect(px, py + 1, px + 2, py + 1, C_BLACK)
                drect(px + 1, py, px + 1, py + 2, C_BLACK)
            else:
                for i, j in ((1, 0), (2, 0), (0, 1), (3, 1),
                             (0, 2), (3, 2), (1, 3), (2, 3)):
                    dpixel(px + i, py + j, C_BLACK)

    def hud(self):
        drect(0, 0, 127, TOP - 2, C_WHITE)
        dtext(1, 0, C_BLACK, "YOU " + str(self.you.score))
        s = max(0, (self.left + 999) // 1000)
        clock = str(s // 60) + ":" + ("0" if s % 60 < 10 else "") + str(s % 60)
        dtext_opt(64, 0, C_BLACK, C_NONE, DTEXT_CENTER, DTEXT_TOP, clock, -1)
        dtext_opt(126, 0, C_BLACK, C_NONE, DTEXT_RIGHT, DTEXT_TOP,
                  "CPU " + str(self.cpu.score), -1)

    def redraw(self):
        self.frame()
        for x, y in self.fruits:
            self.cell(x, y, FRUIT)
        for sn in (self.you, self.cpu):
            for x, y in sn.body:
                self.cell(x, y, sn.who)
        self.hud()
        dupdate()

    # ---- board ----
    def spawn(self, sn):
        # nearest free row to the middle, on your own side
        mid = self.rows // 2
        order = [mid]
        for d in range(1, self.rows):
            if mid - d >= 0:
                order.append(mid - d)
            if mid + d < self.rows:
                order.append(mid + d)
        if sn.who == YOU:
            xs = (1, 2, 3, 4)
            d = 0
        else:
            c = self.cols
            xs = (c - 2, c - 3, c - 4, c - 5)
            d = 2
        for y in order:
            if all(self.at(x, y) == EMPTY for x in xs):
                self.place(sn, [(x, y) for x in xs], d)
                return
        for _ in range(500):
            x = randint(0, self.cols - 4)
            y = randint(0, self.rows - 1)
            if all(self.at(x + i, y) == EMPTY for i in range(4)):
                self.place(sn, [(x + i, y) for i in range(4)], 0)
                return
        sn.body = []

    def place(self, sn, cells, d):
        sn.body = cells
        sn.dir = d
        sn.turns = []
        for x, y in cells:
            self.cell(x, y, sn.who)

    def refill(self):
        if len(self.fruits) >= self.cfg["fruit"]:
            return
        free = 0
        for g in self.grid:
            if g == EMPTY:
                free += 1
        while len(self.fruits) < self.cfg["fruit"] and free > 0:
            x = randint(0, self.cols - 1)
            y = randint(0, self.rows - 1)
            if self.at(x, y) == EMPTY:
                self.fruits.append((x, y))
                self.cell(x, y, FRUIT)
                free -= 1

    # ---- CPU: avoid obstacles, then one step closer to the nearest fruit ----
    def ai_dir(self):
        a = self.cpu
        if not a.body:
            return a.dir
        opts = [d for d in range(4) if d != (a.dir + 2) % 4]
        if randint(0, 99) >= SMART[self.cfg["ai"]]:
            return opts[randint(0, 2)]
        hx, hy = a.body[-1]
        safe = [d for d in opts if self.at(hx + DX[d], hy + DY[d]) in (EMPTY, FRUIT)]
        if not safe:
            return a.dir
        best = 10000
        tgt = None
        for f in self.fruits:
            dd = abs(f[0] - hx) + abs(f[1] - hy)
            if dd < best:
                best = dd
                tgt = f
        if tgt:
            closer = [d for d in safe
                      if abs(tgt[0] - hx - DX[d]) + abs(tgt[1] - hy - DY[d]) < best]
            if closer:
                return a.dir if a.dir in closer else closer[randint(0, len(closer) - 1)]
        return a.dir if a.dir in safe else safe[randint(0, len(safe) - 1)]

    def key(self, k):
        # queue up to 2 turns so quick taps aren't lost. Presses that repeat
        # or reverse the planned direction are ignored, so they can't cancel
        # a turn. A 2nd turn only counts once the 1st key is released, so a
        # brushed neighbouring arrow doesn't add a surprise turn.
        d = ARROWS.get(k)
        sn = self.you
        if d is None or len(sn.turns) >= 2:
            return
        if sn.turns and keydown_any(*KEYS[sn.turns[-1]]):
            return
        last = sn.turns[-1] if sn.turns else sn.dir
        if d != last and d != (last + 2) % 4:
            sn.turns.append(d)

    # ---- one step for both snakes ----
    def step(self):
        you, cpu = self.you, self.cpu
        if you.turns:
            you.dir = you.turns.pop(0)
        cpu.dir = self.ai_dir()
        snakes = (you, cpu)
        heads = []
        eats = []
        for sn in snakes:
            if sn.body:
                hx, hy = sn.body[-1]
                h = (hx + DX[sn.dir], hy + DY[sn.dir])
            else:
                h = None
            heads.append(h)
            eats.append(h is not None and self.at(h[0], h[1]) == FRUIT)
        dead = [False, False]
        for i in (0, 1):
            h = heads[i]
            if h is None:
                continue
            g = self.at(h[0], h[1])
            if g == -1:
                dead[i] = True
            elif g == YOU or g == CPU:
                # a tail that moves away this step frees its cell
                freed = False
                for k in (0, 1):
                    sk = snakes[k]
                    if sk.body and not eats[k] and sk.body[0] == h:
                        freed = True
                dead[i] = not freed
        if heads[0] is not None and heads[0] == heads[1]:
            dead[0] = dead[1] = True     # head-on
        for i in (0, 1):
            if dead[i]:
                sn = snakes[i]
                for x, y in sn.body:
                    self.cell(x, y, EMPTY)
                sn.body = []
                sn.score = 0
        for i in (0, 1):
            sn = snakes[i]
            h = heads[i]
            if dead[i] or h is None:
                continue
            if eats[i]:
                sn.score += 1
                self.fruits.remove(h)
            else:
                tx, ty = sn.body.pop(0)
                if self.at(tx, ty) == sn.who:
                    self.cell(tx, ty, EMPTY)
            sn.body.append(h)
            self.cell(h[0], h[1], sn.who)
        for i in (0, 1):
            if dead[i] or not snakes[i].body:
                self.spawn(snakes[i])
        self.refill()
        self.hud()
        dupdate()


def box(lines):
    h = 9 * len(lines) + 5
    y0 = 36 - h // 2
    drect_border(14, y0, 113, y0 + h, C_WHITE, 1, C_BLACK)
    for i, s in enumerate(lines):
        dtext_opt(64, y0 + 3 + 9 * i, C_BLACK, C_NONE, DTEXT_CENTER, DTEXT_TOP, s, -1)
    dupdate()


def wait_keys(keys):
    clearevents()
    while True:
        ev = getkey()
        if ev.key in keys:
            return ev.key


def menu(cfg):
    row = 0
    while True:
        dclear(C_WHITE)
        dtext_opt(64, 0, C_BLACK, C_NONE, DTEXT_CENTER, DTEXT_TOP, "SNAKE DUEL", -1)
        dhline(8, C_BLACK)
        for i, (label, key, vals) in enumerate(OPTS):
            y = 10 + 8 * i
            if i == row:
                dtext(2, y, C_BLACK, ">")
            dtext(10, y, C_BLACK, label)
            dtext_opt(124, y, C_BLACK, C_NONE, DTEXT_RIGHT, DTEXT_TOP,
                      "< " + fmt(key, cfg[key]) + " >", -1)
        dtext(2, 56, C_BLACK, "EXE: start")
        dtext_opt(126, 56, C_BLACK, C_NONE, DTEXT_RIGHT, DTEXT_TOP, "EXIT: quit", -1)
        dupdate()
        k = wait_keys(tuple(ARROWS) + (KEY_EXE, KEY_EXIT))
        if k in ARROWS:
            k = KEYS[ARROWS[k]][0]   # 8/2/4/6 act like the arrows
        if k == KEY_UP:
            row = (row - 1) % len(OPTS)
        elif k == KEY_DOWN:
            row = (row + 1) % len(OPTS)
        elif k in (KEY_LEFT, KEY_RIGHT):
            label, key, vals = OPTS[row]
            i = vals.index(cfg[key]) + (1 if k == KEY_RIGHT else -1)
            cfg[key] = vals[max(0, min(len(vals) - 1, i))]
        elif k == KEY_EXE:
            return True
        else:
            return False


def play(cfg):
    # returns True to play again, False for the menu
    g = Duel(cfg)
    period = 1000 // cfg["speed"]
    clearevents()
    end = now() + g.left
    t = now() + period
    while True:
        while now() < t:
            ev = pollevent()
            while ev.type != KEYEV_NONE:
                if ev.type == KEYEV_DOWN:
                    if ev.key == KEY_EXIT:
                        g.left = end - now()
                        box(["PAUSED", "EXE: resume", "EXIT: menu"])
                        if wait_keys((KEY_EXE, KEY_EXIT)) == KEY_EXIT:
                            return False
                        g.redraw()
                        clearevents()
                        end = now() + g.left
                        t = now() + period
                    else:
                        g.key(ev.key)
                ev = pollevent()
        t += period
        if t <= now():
            t = now() + period   # fell behind: skip ahead, never rush extra moves
        g.left = end - now()
        g.step()
        if g.left <= 0:
            g.left = 0
            g.hud()
            y, c = g.you.score, g.cpu.score
            res = "YOU WIN!" if y > c else ("CPU WINS" if c > y else "DRAW")
            box(["TIME UP!", res, "YOU " + str(y) + "  CPU " + str(c),
                 "EXE: again", "EXIT: menu"])
            return wait_keys((KEY_EXE, KEY_EXIT)) == KEY_EXE


cfg = {"blk": 4, "speed": 4, "fruit": 3, "ai": 3, "time": 90}
while menu(cfg):
    while play(cfg):
        pass
