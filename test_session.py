"""Tests for the shared UI controller and input hardening."""
import math
import unittest
from session import GameSession
from cue import Cue
from vector import Vector

class TestSession(unittest.TestCase):
    def test_zero_power_does_not_launch(self):
        g=GameSession();g.set_power(0)
        self.assertFalse(g.shoot());self.assertEqual(g.state,'aim')
    def test_animation_locks_controls_and_finishes(self):
        g=GameSession();self.assertTrue(g.shoot(0,100));self.assertFalse(g.shoot())
        g.set_power(10);self.assertEqual(g.power,100)
        for _ in range(1200):
            g.update(1/60)
            if g.state!='rolling':break
        self.assertEqual(g.shot_count,1);self.assertNotEqual(g.state,'rolling')
    def test_guide_stops_before_first_target(self):
        g=GameSession();self.assertAlmostEqual(g.aim_distance(),340,delta=1)
    def test_invalid_inputs_rejected(self):
        g=GameSession();self.assertFalse(g.shoot(math.nan,70))
        with self.assertRaises(ValueError):Cue(angle=math.inf)
        with self.assertRaises(ValueError):Cue(power=math.nan)
    def test_reset(self):
        g=GameSession();g.set_power(10);g.reset()
        self.assertTrue(g.match.is_break);self.assertEqual(g.power,70)
        self.assertEqual(len(g.table.balls),16)

if __name__=='__main__':unittest.main()
