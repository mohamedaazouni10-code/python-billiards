"""Independent polymorphic rules: foul, win, group assignment and replay."""

from abc import ABC, abstractmethod
from player import VALID_GROUPS, other_group

class ShotResult:

    def __init__(self):
        self.foul = False
        self.replay = False
        self.winner = None
        self.messages = []

class Rule(ABC):

    @abstractmethod
    def apply(self, shot, match, result):
        pass

    @staticmethod
    def _pocketed(shot, ball_group):
        return any((b.ball_group() == ball_group for b in shot.pocketed_balls))

    @staticmethod
    def _group_cleared_before(group, shot, match):
        if group is None:
            return False
        if any((b.ball_group() == group for b in shot.pocketed_balls)):
            return False
        remaining = [b for b in match.table.balls if b.ball_group() == group and (not b.pocketed)]
        return not remaining

class FoulRule(Rule):

    def apply(self, shot, match, result):
        player = match.current_player
        reasons = []
        if self._pocketed(shot, 'cue'):
            reasons.append('cue ball pocketed')
        first = shot.first_contact
        if first is None:
            reasons.append('no object ball contacted')
        elif not self._valid_first_contact(first, player, shot, match):
            reasons.append('wrong first ball contacted')
        if reasons:
            result.foul = True
            for reason in reasons:
                result.messages.append(f'Foul: {reason}.')

    def _valid_first_contact(self, first, player, shot, match):
        contact_group = first.ball_group()
        if player.group is None:
            return contact_group in VALID_GROUPS
        if self._group_cleared_before(player.group, shot, match):
            return contact_group == 'eight'
        return contact_group == player.group

class WinRule(Rule):

    def apply(self, shot, match, result):
        if not self._pocketed(shot, 'eight'):
            return
        player = match.current_player
        if result.foul:
            result.winner = match.opponent
            result.messages.append(f'Eight ball pocketed with a foul: {player.name} loses.')
        elif not self._group_cleared_before(player.group, shot, match):
            result.winner = match.opponent
            result.messages.append(f'Eight ball pocketed too early: {player.name} loses.')
        else:
            result.winner = player
            result.messages.append(f'Eight ball pocketed: {player.name} wins!')

class AssignmentRule(Rule):

    def apply(self, shot, match, result):
        if match.is_break or result.foul or result.winner is not None:
            return
        player = match.current_player
        if player.group is not None:
            return
        for ball in shot.pocketed_balls:
            group = ball.ball_group()
            if group in VALID_GROUPS:
                player.assign_group(group)
                match.opponent.assign_group(other_group(group))
                result.messages.append(f'{player.name} plays {group}s; {match.opponent.name} plays {other_group(group)}s.')
                return

class ReplayRule(Rule):

    def apply(self, shot, match, result):
        if result.foul or result.winner is not None:
            return
        player = match.current_player
        targets = VALID_GROUPS if player.group is None else (player.group,)
        if any((b.ball_group() in targets for b in shot.pocketed_balls)):
            result.replay = True
            result.messages.append(f'{player.name} shoots again.')
