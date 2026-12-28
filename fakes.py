"""Lightweight test doubles for isolated rule tests."""

from types import SimpleNamespace

class FakeBall:

    def __init__(self, group, number=0, x=0, y=0):
        self.group = group
        self.number = number
        self.position = SimpleNamespace(x=x, y=y)
        self.pocketed = False

    def ball_group(self):
        return self.group

class FakeTable:

    def __init__(self):
        self.cue_ball = FakeBall('cue', 0, 200, 200)
        self.solids = [FakeBall('solid', n, 400, 100 + 20 * n) for n in (1, 2, 3)]
        self.stripes = [FakeBall('stripe', n, 500, 100 + 20 * n) for n in (9, 10, 11)]
        self.eight = FakeBall('eight', 8, 450, 200)
        self.balls = [self.cue_ball] + self.solids + self.stripes + [self.eight]
        self.respots = 0

    def rack(self):
        pass

    def respot_cue_ball(self):
        self.cue_ball.pocketed = False
        self.respots += 1

class FakeShot:

    def __init__(self, first_contact=None, pocketed_balls=None):
        self.first_contact = first_contact
        self.pocketed_balls = list(pocketed_balls or [])

class FakeCue:

    def __init__(self):
        self.strikes = []

    def strike(self, cue_ball, angle, power):
        self.strikes.append((angle, power))

class FakePhysics:

    def __init__(self):
        self._shots = []

    def schedule(self, shot):
        self._shots.append(shot)

    def simulate(self, table):
        shot = self._shots.pop(0)
        for ball in shot.pocketed_balls:
            ball.pocketed = True
        return shot
