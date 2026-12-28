"""Fixed-step motion, friction, pocket detection and collision resolution."""

from collisions import RailCollision, BallCollision
from config import DT
from shot import Shot
MAX_STEPS = 240 * 120

class PhysicsEngine:

    def __init__(self):
        self._rail = RailCollision()
        self._collision = BallCollision()

    def step(self, table, dt, shot):
        active = [b for b in table.balls if not b.pocketed]
        for ball in active:
            ball.move(dt)
            ball.slow_down(dt)
        for ball in active:
            if any((p.contains(ball) for p in table.pockets)):
                ball.pocket()
                shot.pocketed_balls.append(ball)
        remaining = [b for b in active if not b.pocketed]
        for ball in remaining:
            self._rail.resolve(ball, table)
        for i, a in enumerate(remaining):
            for b in remaining[i + 1:]:
                if self._collision.detect(a, b) and self._collision.resolve(a, b):
                    self._record_first_contact(shot, table, a, b)

    @staticmethod
    def _record_first_contact(shot, table, a, b):
        if shot.first_contact is not None:
            return
        white = table.cue_ball
        if a is white:
            shot.first_contact = b
        elif b is white:
            shot.first_contact = a

    def all_stopped(self, table):
        return not any((b.is_moving() for b in table.balls if not b.pocketed))

    def simulate(self, table):
        shot = Shot()
        for _ in range(MAX_STEPS):
            self.step(table, DT, shot)
            if self.all_stopped(table):
                break
        else:
            from vector import Vector
            for b in table.balls:
                b.velocity = Vector(0, 0)
        return shot
