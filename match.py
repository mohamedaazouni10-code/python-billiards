"""Match orchestration, ordered rules, scoring and turn changes."""

import math
from rules import Rule, FoulRule, WinRule, AssignmentRule, ReplayRule, ShotResult

class MatchOver(Exception):
    pass

class Match:

    def __init__(self, player1, player2, table, cue, engine, rules=None):
        self._players = (player1, player2)
        self._current_index = 0
        self._table = table
        self._cue = cue
        self._engine = engine
        self._rules = list(rules) if rules is not None else [FoulRule(), WinRule(), AssignmentRule(), ReplayRule()]
        self._shot_count = 0
        self._winner = None

    @property
    def table(self):
        return self._table

    @property
    def players(self):
        return self._players

    @property
    def current_player(self):
        return self._players[self._current_index]

    @property
    def opponent(self):
        return self._players[1 - self._current_index]

    @property
    def is_break(self):
        return self._shot_count == 0

    @property
    def finished(self):
        return self._winner is not None

    @property
    def winner(self):
        return self._winner

    @property
    def engine(self):
        return self._engine

    def add_rule(self, rule):
        if not isinstance(rule, Rule):
            raise TypeError('Expected a Rule instance.')
        self._rules.append(rule)

    def launch(self, angle, power):
        if self.finished:
            raise MatchOver('The match is over.')
        if not math.isfinite(angle):
            raise ValueError("Angle must be finite.")
        if not 0 <= power <= 100:
            raise ValueError('Power must be between 0 and 100.')
        self._cue.strike(self._table.cue_ball, angle, power)

    def conclude(self, shot):
        result = ShotResult()
        for rule in self._rules:
            rule.apply(shot, self, result)
        self._update_scores(shot)
        self._finish_turn(result)
        return result

    def play_shot(self, angle, power):
        self.launch(angle, power)
        shot = self._engine.simulate(self._table)
        return self.conclude(shot)

    def _update_scores(self, shot):
        player = self.current_player
        if player.group is None:
            return
        points = sum((1 for b in shot.pocketed_balls if b.ball_group() == player.group))
        player.add_points(points)

    def _finish_turn(self, result):
        self._shot_count += 1
        if result.winner is not None:
            self._winner = result.winner
            return
        if self._table.cue_ball.pocketed:
            self._table.respot_cue_ball()
        if result.foul or not result.replay:
            self._current_index = 1 - self._current_index
