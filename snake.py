# SNAKE for PythonExtra (fx-9750GIII / fx-9860GIII)
# Real-time arrows via the gint module.
# Menu: LEFT/RIGHT block size, UP/DOWN speed,
#       EXE start, EXIT quit.
# In game: arrows or 8/4/6/2 steer, EXIT pauses.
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
SIZES = (2, 3, 4)


class Game:
    def __init__(self, blk, speed, hi):
        self.b = blk
        self.cols = FW // blk
        self.rows = FH // blk
        self.ox = 1 + (FW - self.cols * blk) // 2
        self.oy = TOP + (FH - self.rows * blk) // 2
        self.period = 1000 // speed
        self.hi = hi
        self.score = 0
        self.grid = bytearray(self.cols * self.rows)
        self.turns = []   # queued turns (up to 2)
        self.dir = 0
        y = self.rows // 2
        self.body = [(1, y), (2, y), (3, y), (4, y)]  # tail ... head
        dclear(C_WHITE)
        drect_border(0, TOP - 1, 127, 63, C_WHITE, 1, C_BLACK)
        for x, y in self.body:
            self.grid[y * self.cols + x] = 1
            self.cell(x, y, 1)
        self.food()
        self.hud()
        dupdate()

    def cell(self, x, y, kind):
        b = self.b
        px = self.ox + x * b
        py = self.oy + y * b
        if kind == 0:
            drect(px, py, px + b - 1, py + b - 1, C_WHITE)
        elif kind == 1:
            g = 1 if b > 2 else 0   # 1px gap between segments when there is room
            drect(px, py, px + b - 1 - g, py + b - 1 - g, C_BLACK)
        elif b > 2:
            drect_border(px, py, px + b - 1, py + b - 1, C_WHITE, 1, C_BLACK)
        else:
            dpixel(px, py, C_BLACK)
            dpixel(px + 1, py + 1, C_BLACK)

    def hud(self):
        drect(0, 0, 127, TOP - 2, C_WHITE)
        dtext(1, 0, C_BLACK, "SCORE " + str(self.score))
        dtext(84, 0, C_BLACK, "HI " + str(self.hi))

    def food(self):
        if len(self.body) >= self.cols * self.rows:
            self.fx = -1
            return
        while True:
            x = randint(0, self.cols - 1)
            y = randint(0, self.rows - 1)
            if not self.grid[y * self.cols + x]:
                self.fx, self.fy = x, y
                self.grid[y * self.cols + x] = 2
                self.cell(x, y, 2)
                return

    def redraw(self):
        dclear(C_WHITE)
        drect_border(0, TOP - 1, 127, 63, C_WHITE, 1, C_BLACK)
        for x, y in self.body:
            self.cell(x, y, 1)
        if self.fx >= 0:
            self.cell(self.fx, self.fy, 2)
        self.hud()
        dupdate()

    def key(self, k):
        # queue up to 2 turns so quick taps aren't lost. Presses that repeat
        # or reverse the planned direction are ignored, so they can't cancel
        # a turn. A 2nd turn only counts once the 1st key is released, so a
        # brushed neighbouring arrow doesn't add a surprise turn.
        d = ARROWS.get(k)
        if d is None or len(self.turns) >= 2:
            return
        if self.turns and keydown_any(*KEYS[self.turns[-1]]):
            return
        last = self.turns[-1] if self.turns else self.dir
        if d != last and d != (last + 2) % 4:
            self.turns.append(d)

    def step(self):
        # returns True while the snake is alive
        if self.turns:
            self.dir = self.turns.pop(0)
        hx, hy = self.body[-1]
        nx = hx + DX[self.dir]
        ny = hy + DY[self.dir]
        if nx < 0 or ny < 0 or nx >= self.cols or ny >= self.rows:
            return False
        g = self.grid[ny * self.cols + nx]
        tx, ty = self.body[0]
        if g == 1 and (nx, ny) != (tx, ty):
            return False
        if g == 2:
            self.score += 1
            if self.score > self.hi:
                self.hi = self.score
            self.hud()
        else:
            # erase only the tail ...
            self.body.pop(0)
            self.grid[ty * self.cols + tx] = 0
            self.cell(tx, ty, 0)
        # ... and draw only the new head
        self.body.append((nx, ny))
        self.grid[ny * self.cols + nx] = 1
        self.cell(nx, ny, 1)
        if g == 2:
            self.food()
            if self.fx < 0:
                dupdate()
                return False
        dupdate()
        return True


def box(lines):
    h = 10 * len(lines) + 4
    y0 = 36 - h // 2
    drect_border(14, y0, 113, y0 + h, C_WHITE, 1, C_BLACK)
    for i, s in enumerate(lines):
        dtext(19, y0 + 4 + 10 * i, C_BLACK, s)
    dupdate()


def wait_keys(keys):
    clearevents()
    while True:
        ev = getkey()
        if ev.key in keys:
            return ev.key


def menu(blk, speed):
    while True:
        dclear(C_WHITE)
        dtext(46, 2, C_BLACK, "SNAKE")
        dhline(11, C_BLACK)
        dtext(4, 16, C_BLACK, "< > Block: " + str(blk) + "x" + str(blk))
        dtext(4, 26, C_BLACK, "^ v Speed: " + str(speed) + "/s")
        dtext(4, 40, C_BLACK, "EXE: start")
        dtext(4, 50, C_BLACK, "EXIT: quit")
        dupdate()
        k = wait_keys(tuple(ARROWS) + (KEY_EXE, KEY_EXIT))
        if k in ARROWS:
            k = KEYS[ARROWS[k]][0]   # 8/2/4/6 act like the arrows
        i = SIZES.index(blk)
        if k == KEY_LEFT:
            blk = SIZES[max(0, i - 1)]
        elif k == KEY_RIGHT:
            blk = SIZES[min(len(SIZES) - 1, i + 1)]
        elif k == KEY_UP:
            speed = min(16, speed + 1)
        elif k == KEY_DOWN:
            speed = max(1, speed - 1)
        elif k == KEY_EXE:
            return blk, speed
        else:
            return None


def play(blk, speed, hi):
    g = Game(blk, speed, hi)
    clearevents()
    t = now() + g.period
    while True:
        # read every key event while waiting for the next move
        while now() < t:
            ev = pollevent()
            while ev.type != KEYEV_NONE:
                if ev.type == KEYEV_DOWN:
                    if ev.key == KEY_EXIT:
                        box(["PAUSED", "EXE: resume", "EXIT: menu"])
                        if wait_keys((KEY_EXE, KEY_EXIT)) == KEY_EXIT:
                            return g.hi, False
                        g.redraw()
                        clearevents()
                        t = now() + g.period
                    else:
                        g.key(ev.key)
                ev = pollevent()
        t += g.period
        if t <= now():
            t = now() + g.period   # fell behind: skip ahead, never rush extra moves
        if not g.step():
            won = g.fx < 0
            box(["BOARD FULL!" if won else "GAME OVER",
                 "SCORE " + str(g.score), "EXE: again", "EXIT: menu"])
            return g.hi, wait_keys((KEY_EXE, KEY_EXIT)) == KEY_EXE


blk, speed, hi = 4, 4, 0
while True:
    choice = menu(blk, speed)
    if choice is None:
        break
    blk, speed = choice
    again = True
    while again:
        hi, again = play(blk, speed, hi)
