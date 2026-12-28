"""Regression tests adapted from the original coursework."""

import unittest
from balls import Ball, CueBall, EightBall, SolidBall, StripeBall
from config import FRICTION, BALL_RADIUS
from table import Table
from vector import Vector

class TestVector(unittest.TestCase):

    def test_operations(self):
        self.assertEqual(Vector(1, 2) + Vector(3, 4), Vector(4, 6))
        self.assertEqual(Vector(3, 4) - Vector(1, 1), Vector(2, 3))
        self.assertEqual(Vector(1, 2) * 3, Vector(3, 6))
        self.assertEqual(Vector(3, 4).length(), 5)
        self.assertEqual(Vector(1, 2).dot(Vector(3, 4)), 11)

    def test_new_vector(self):
        a = Vector(1, 1)
        b = a + Vector(1, 1)
        self.assertIsNot(a, b)
        self.assertEqual(a, Vector(1, 1))

    def test_normalized(self):
        self.assertEqual(Vector(0, 5).normalized(), Vector(0, 1))
        self.assertEqual(Vector(0, 0).normalized(), Vector(0, 0))

class TestBalls(unittest.TestCase):

    def test_abstract(self):
        with self.assertRaises(TypeError):
            Ball(1, Vector(0, 0))

    def test_types(self):
        self.assertEqual(CueBall(0, Vector(0, 0)).ball_group(), 'cue')
        self.assertEqual(SolidBall(3, Vector(0, 0)).ball_group(), 'solid')
        self.assertEqual(EightBall(8, Vector(0, 0)).ball_group(), 'eight')
        self.assertEqual(StripeBall(9, Vector(0, 0)).ball_group(), 'stripe')
        with self.assertRaises(ValueError):
            SolidBall(9, Vector(0, 0))

    def test_number_read_only(self):
        with self.assertRaises(AttributeError):
            SolidBall(1, Vector(0, 0)).number = 5

    def test_friction_no_reversal(self):
        b = SolidBall(1, Vector(0, 0))
        b.velocity = Vector(100, 0)
        b.slow_down(10)
        self.assertFalse(b.is_moving())

    def test_friction_reduces_speed(self):
        b = SolidBall(1, Vector(0, 0))
        b.velocity = Vector(0, 300)
        b.slow_down(1)
        self.assertAlmostEqual(b.velocity.length(), 300 - FRICTION)

    def test_move_and_pocket(self):
        b = SolidBall(1, Vector(0, 0))
        b.velocity = Vector(10, 20)
        b.move(0.5)
        self.assertEqual(b.position, Vector(5, 10))
        b.pocket()
        self.assertTrue(b.pocketed)
        self.assertFalse(b.is_moving())

class TestTable(unittest.TestCase):

    def test_composition(self):
        t = Table()
        t.rack()
        self.assertEqual(len(t.balls), 16)
        self.assertEqual(len(t.pockets), 6)
        self.assertEqual(t.cue_ball.position, Vector(200, 200))

    def test_no_overlap(self):
        t = Table()
        balls = t.balls
        for i, a in enumerate(balls):
            for b in balls[i + 1:]:
                self.assertGreater((a.position - b.position).length(), 2 * BALL_RADIUS)

    def test_eight_center_and_seven_each(self):
        t = Table()
        eight = [b for b in t.balls if b.ball_group() == 'eight'][0]
        self.assertAlmostEqual(eight.position.y, 200)
        self.assertEqual(sum((b.ball_group() == 'solid' for b in t.balls)), 7)
        self.assertEqual(sum((b.ball_group() == 'stripe' for b in t.balls)), 7)

    def test_respot_clear(self):
        t = Table()
        t.cue_ball.pocket()
        t.respot_cue_ball()
        self.assertFalse(t.cue_ball.pocketed)
        self.assertEqual(t.cue_ball.position, Vector(200, 200))

    def test_respot_occupied(self):
        t = Table()
        other = [b for b in t.balls if b.ball_group() == 'solid'][0]
        other.position = Vector(200, 200)
        t.cue_ball.pocket()
        t.respot_cue_ball()
        d = (t.cue_ball.position - other.position).length()
        self.assertGreaterEqual(d, 2 * BALL_RADIUS)
        self.assertFalse(t.cue_ball.pocketed)
if __name__ == '__main__':
    unittest.main()
