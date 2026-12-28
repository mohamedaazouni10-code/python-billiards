"""Regression tests adapted from the original coursework."""

import math
import unittest
from balls import CueBall, SolidBall
from collisions import RailCollision, BallCollision
from config import HEIGHT, WIDTH, BALL_RADIUS, SPEED_PER_POWER
from shot import Shot
from engine import PhysicsEngine
from cue import Cue
from table import Table
from vector import Vector

def empty_table():
    t = Table()
    for b in t.balls:
        if b is not t.cue_ball:
            b.pocket()
    return t

class TestCue(unittest.TestCase):

    def test_bounded_angle_and_power(self):
        q = Cue()
        q.angle = -90
        q.power = 500
        self.assertEqual(q.angle, 270)
        self.assertEqual(q.power, 100)
        q.power = -3
        self.assertEqual(q.power, 0)

    def test_strike(self):
        b = CueBall(0, Vector(0, 0))
        Cue().strike(b, 90, 50)
        self.assertAlmostEqual(b.velocity.x, 0)
        self.assertAlmostEqual(b.velocity.y, 50 * SPEED_PER_POWER)

class TestCollisions(unittest.TestCase):

    def test_head_on_collision(self):
        a = CueBall(0, Vector(100, 100))
        b = SolidBall(1, Vector(119, 100))
        a.velocity = Vector(50, 0)
        c = BallCollision()
        self.assertTrue(c.detect(a, b))
        self.assertTrue(c.resolve(a, b))
        self.assertEqual(a.velocity, Vector(0, 0))
        self.assertEqual(b.velocity, Vector(50, 0))

    def test_separating_balls(self):
        a = CueBall(0, Vector(100, 100))
        b = SolidBall(1, Vector(119, 100))
        b.velocity = Vector(50, 0)
        self.assertFalse(BallCollision().resolve(a, b))
        self.assertEqual(b.velocity, Vector(50, 0))

    def test_no_detection_when_far(self):
        a = CueBall(0, Vector(100, 100))
        b = SolidBall(1, Vector(150, 100))
        self.assertFalse(BallCollision().detect(a, b))

    def test_rail_bounces(self):
        t = Table()
        r = BALL_RADIUS
        case = [(Vector(r - 2, 200), Vector(-100, 30), 'x'), (Vector(WIDTH - r + 2, 200), Vector(100, 30), 'x'), (Vector(300, r - 2), Vector(30, -100), 'y'), (Vector(300, HEIGHT - r + 2), Vector(30, 100), 'y')]
        for pos, speed, axis in case:
            b = SolidBall(1, pos)
            b.velocity = speed
            RailCollision().resolve(b, t)
            if axis == 'x':
                self.assertEqual((b.velocity.x, b.velocity.y), (-speed.x, speed.y))
            else:
                self.assertEqual((b.velocity.x, b.velocity.y), (speed.x, -speed.y))
            self.assertTrue(r <= b.position.x <= WIDTH - r)
            self.assertTrue(r <= b.position.y <= HEIGHT - r)

    def test_no_bounce_when_moving_away(self):
        t = Table()
        b = SolidBall(1, Vector(BALL_RADIUS - 2, 200))
        b.velocity = Vector(100, 0)
        self.assertEqual(RailCollision().detect(b, t), [])

class TestPhysics(unittest.TestCase):

    def test_all_stopped(self):
        t = Table()
        m = PhysicsEngine()
        self.assertTrue(m.all_stopped(t))
        t.cue_ball.velocity = Vector(10, 0)
        self.assertFalse(m.all_stopped(t))

    def test_first_contact(self):
        t = Table()
        Cue().strike(t.cue_ball, 0, 60)
        shot = PhysicsEngine().simulate(t)
        self.assertEqual(shot.first_contact.number, 1)

    def test_no_contact(self):
        t = Table()
        Cue().strike(t.cue_ball, 180, 5)
        shot = PhysicsEngine().simulate(t)
        self.assertIsNone(shot.first_contact)
        self.assertEqual(shot.pocketed_balls, [])

    def test_ball_enters_pocket(self):
        t = empty_table()
        t.cue_ball.position = Vector(100, 100)
        Cue().strike(t.cue_ball, 225, 40)
        shot = PhysicsEngine().simulate(t)
        self.assertEqual(shot.pocketed_balls, [t.cue_ball])
        self.assertTrue(t.cue_ball.pocketed)

    def test_step_matches_simulation(self):
        t = Table()
        Cue().strike(t.cue_ball, 0, 60)
        m, shot = (PhysicsEngine(), Shot())
        for _ in range(100000):
            m.step(t, 1 / 240, shot)
            if m.all_stopped(t):
                break
        self.assertTrue(m.all_stopped(t))
        self.assertIsNotNone(shot.first_contact)
if __name__ == '__main__':
    unittest.main()
