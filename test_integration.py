"""Regression tests adapted from the original coursework."""

import random
import unittest
from config import HEIGHT, WIDTH, BALL_RADIUS
from player import Player
from engine import PhysicsEngine
from match import Match
from cue import Cue
from table import Table

class TestIntegration(unittest.TestCase):

    def test_random_games_finish(self):
        for seed in range(5):
            random.seed(seed)
            table = Table()
            match = Match(Player('A'), Player('B'), table, Cue(), PhysicsEngine())
            shots = 0
            while not match.finished and shots < 3000:
                match.play_shot(random.uniform(0, 360), random.uniform(0, 100))
                shots += 1
                for b in table.balls:
                    if not b.pocketed:
                        self.assertTrue(-1 <= b.position.x <= WIDTH + 1)
                        self.assertTrue(-1 <= b.position.y <= HEIGHT + 1)
                        self.assertFalse(b.is_moving())
                self.assertFalse(table.cue_ball.pocketed)
            self.assertTrue(match.finished, f'seed {seed}: did not finish in {shots} shots')

    def test_no_overlapping_balls_after_shot(self):
        random.seed(3)
        table = Table()
        cue, engine = (Cue(), PhysicsEngine())
        cue.strike(table.cue_ball, 0, 100)
        engine.simulate(table)
        active_balls = [b for b in table.balls if not b.pocketed]
        for i, a in enumerate(active_balls):
            for b in active_balls[i + 1:]:
                self.assertGreater((a.position - b.position).length(), 2 * BALL_RADIUS - 2)
if __name__ == '__main__':
    unittest.main()
