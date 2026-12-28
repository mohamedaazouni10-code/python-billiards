"""Regression tests adapted from the original coursework."""

import unittest
from fakes import FakeCue, FakeTable, FakeShot, FakePhysics
from player import Player
from match import Match, MatchOver
from rules import Rule

class TestPlayer(unittest.TestCase):

    def test_group_assigned_once(self):
        j = Player('Alice')
        self.assertIsNone(j.group)
        j.assign_group('solid')
        with self.assertRaises(ValueError):
            j.assign_group('stripe')

    def test_read_only(self):
        j = Player('Alice')
        with self.assertRaises(AttributeError):
            j.score = 5

    def test_points_and_string(self):
        j = Player('Alice')
        j.add_points(2)
        self.assertEqual(j.score, 2)
        self.assertIn('Alice', str(j))

    def test_abstract_rule(self):
        with self.assertRaises(TypeError):
            Rule()

class TestRules(unittest.TestCase):

    def setUp(self):
        self.table = FakeTable()
        self.cue = FakeCue()
        self.engine = FakePhysics()
        self.alice = Player('Alice')
        self.bob = Player('Bob')
        self.match = Match(self.alice, self.bob, self.table, self.cue, self.engine)

    def play(self, first=None, pocketed_balls=()):
        self.engine.schedule(FakeShot(first, list(pocketed_balls)))
        return self.match.play_shot(0, 50)

    def after_break(self):
        self.play(self.table.solids[0])
        self.assertIs(self.match.current_player, self.bob)

    def groups(self, bob_group='solid'):
        self.bob.assign_group(bob_group)
        self.alice.assign_group('stripe' if bob_group == 'solid' else 'solid')

    def test_foul_no_contact(self):
        r = self.play(None)
        self.assertTrue(r.foul)
        self.assertIs(self.match.current_player, self.bob)

    def test_foul_cue_ball_pocketed(self):
        r = self.play(self.table.solids[0], [self.table.cue_ball])
        self.assertTrue(r.foul)
        self.assertEqual(self.table.respots, 1)
        self.assertFalse(self.table.cue_ball.pocketed)
        self.assertIs(self.match.current_player, self.bob)

    def test_foul_wrong_first_contact(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.stripes[0])
        self.assertTrue(r.foul)
        self.assertIs(self.match.current_player, self.alice)

    def test_legal_first_contact(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.solids[0])
        self.assertFalse(r.foul)

    def test_foul_early_eight_contact(self):
        self.after_break()
        r = self.play(self.table.eight)
        self.assertTrue(r.foul)

    def test_cleared_group_requires_eight(self):
        self.after_break()
        self.groups('solid')
        for b in self.table.solids:
            b.pocketed = True
        self.assertTrue(self.play(self.table.stripes[0]).foul)

    def test_cleared_group_eight_contact_ok(self):
        self.after_break()
        self.groups('solid')
        for b in self.table.solids:
            b.pocketed = True
        self.assertFalse(self.play(self.table.eight).foul)

    def test_no_assignment_on_break(self):
        r = self.play(self.table.solids[0], [self.table.stripes[0]])
        self.assertIsNone(self.alice.group)
        self.assertIsNone(self.bob.group)
        self.assertTrue(r.replay)
        self.assertIs(self.match.current_player, self.alice)

    def test_assignment_after_break(self):
        self.after_break()
        r = self.play(self.table.stripes[0], [self.table.stripes[0]])
        self.assertEqual(self.bob.group, 'stripe')
        self.assertEqual(self.alice.group, 'solid')
        self.assertTrue(r.replay)

    def test_assignment_first_pocketed_ball(self):
        self.after_break()
        self.play(self.table.solids[0], [self.table.stripes[0], self.table.solids[1]])
        self.assertEqual(self.bob.group, 'stripe')

    def test_no_assignment_on_foul(self):
        self.after_break()
        self.play(self.table.solids[0], [self.table.solids[1], self.table.cue_ball])
        self.assertIsNone(self.bob.group)

    def test_replay_for_own_group(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.solids[0], [self.table.solids[0]])
        self.assertTrue(r.replay)
        self.assertIs(self.match.current_player, self.bob)

    def test_no_replay_without_pocket(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.solids[0])
        self.assertFalse(r.replay)
        self.assertIs(self.match.current_player, self.alice)

    def test_no_replay_for_opponent_ball(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.solids[0], [self.table.stripes[0]])
        self.assertFalse(r.replay)
        self.assertIs(self.match.current_player, self.alice)

    def test_no_replay_after_foul(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.stripes[0], [self.table.solids[0]])
        self.assertTrue(r.foul)
        self.assertFalse(r.replay)

    def test_eight_on_break_loses(self):
        r = self.play(self.table.solids[0], [self.table.eight])
        self.assertIs(r.winner, self.bob)
        self.assertTrue(self.match.finished)

    def test_early_eight_loses(self):
        self.after_break()
        self.groups('solid')
        r = self.play(self.table.solids[0], [self.table.eight])
        self.assertIs(r.winner, self.alice)

    def test_eight_with_foul_loses(self):
        self.after_break()
        self.groups('solid')
        for b in self.table.solids:
            b.pocketed = True
        r = self.play(self.table.eight, [self.table.eight, self.table.cue_ball])
        self.assertIs(r.winner, self.alice)

    def test_eight_same_shot_as_last_ball_loses(self):
        self.after_break()
        self.groups('solid')
        for b in self.table.solids[:-1]:
            b.pocketed = True
        last = self.table.solids[-1]
        r = self.play(last, [last, self.table.eight])
        self.assertIs(r.winner, self.alice)

    def test_win(self):
        self.after_break()
        self.groups('solid')
        for b in self.table.solids:
            b.pocketed = True
        r = self.play(self.table.eight, [self.table.eight])
        self.assertIs(r.winner, self.bob)
        self.assertTrue(self.match.finished)
        with self.assertRaises(MatchOver):
            self.match.play_shot(0, 50)

    def test_score(self):
        self.after_break()
        self.groups('solid')
        self.play(self.table.solids[0], [self.table.solids[0], self.table.solids[1]])
        self.assertEqual(self.bob.score, 2)
        self.assertEqual(self.alice.score, 0)

    def test_invalid_power_does_not_play(self):
        with self.assertRaises(ValueError):
            self.match.play_shot(0, 150)
        self.assertEqual(self.cue.strikes, [])
        self.assertTrue(self.match.is_break)

    def test_add_rule_without_changing_play_shot(self):

        class BonusRule(Rule):

            def apply(self, shot, match, result):
                result.messages.append('Bonus!')
        self.match.add_rule(BonusRule())
        r = self.play(self.table.solids[0])
        self.assertIn('Bonus!', r.messages)
if __name__ == '__main__':
    unittest.main()
