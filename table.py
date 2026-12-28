"""Table geometry, six pockets, deterministic rack and safe cue-ball respot."""

import math
from balls import CueBall, EightBall, SolidBall, StripeBall
from config import HEIGHT, WIDTH, BALL_RADIUS, POCKET_RADIUS
from vector import Vector

class Pocket:

    def __init__(self, position, radius=POCKET_RADIUS):
        self._position = position
        self._radius = radius

    @property
    def position(self):
        return self._position

    @property
    def radius(self):
        return self._radius

    def contains(self, ball):
        return (ball.position - self._position).length() < self._radius

class Table:
    CUE_START = Vector(200, 200)
    RACK_APEX = Vector(560, 200)

    def __init__(self, width=WIDTH, height=HEIGHT):
        self._width = width
        self._height = height
        self._pockets = [Pocket(Vector(x, y)) for y in (0, height) for x in (0, width / 2, width)]
        self._balls = []
        self._cue_ball = None
        self.rack()

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height

    @property
    def pockets(self):
        return list(self._pockets)

    @property
    def balls(self):
        return list(self._balls)

    @property
    def cue_ball(self):
        return self._cue_ball

    def rack(self):
        r = BALL_RADIUS
        dx = math.sqrt(3) * r + 0.2
        dy = 2 * r + 0.2
        self._cue_ball = CueBall(0, Vector(self.CUE_START.x, self.CUE_START.y))
        balls = [self._cue_ball]
        solids, stripes = (iter(range(1, 8)), iter(range(9, 16)))
        alternating = 0
        for row in range(5):
            for i in range(row + 1):
                pos = Vector(self.RACK_APEX.x + row * dx, self.RACK_APEX.y + (i - row / 2) * dy)
                if row == 2 and i == 1:
                    balls.append(EightBall(8, pos))
                elif alternating % 2 == 0:
                    balls.append(SolidBall(next(solids), pos))
                    alternating += 1
                else:
                    balls.append(StripeBall(next(stripes), pos))
                    alternating += 1
        self._balls = balls

    def respot_cue_ball(self):
        pos = self._nearest_clear(self.CUE_START)
        self._cue_ball.respot(pos)

    def _is_clear(self, pos):
        r = BALL_RADIUS
        if not (r <= pos.x <= self._width - r and r <= pos.y <= self._height - r):
            return False
        if any(((pos - p.position).length() < p.radius + 1 for p in self._pockets)):
            return False
        return all(((pos - b.position).length() >= 2 * r + 0.5 for b in self._balls if b is not self._cue_ball and (not b.pocketed)))

    def _nearest_clear(self, start):
        if self._is_clear(start):
            return Vector(start.x, start.y)
        candidates = []
        r = BALL_RADIUS
        for x in range(r, int(self._width) - r + 1, 5):
            for y in range(r, int(self._height) - r + 1, 5):
                p = Vector(x, y)
                candidates.append(((p - start).length(), x, y))
        candidates.sort()
        for _, x, y in candidates:
            if self._is_clear(Vector(x, y)):
                return Vector(x, y)
        return Vector(start.x, start.y)
