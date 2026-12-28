"""Encapsulated player identity, group and score."""

VALID_GROUPS = ('solid', 'stripe')

def other_group(group):
    if group not in VALID_GROUPS:
        raise ValueError(f'Invalid group: {group!r}')
    return 'stripe' if group == 'solid' else 'solid'

class Player:

    def __init__(self, name):
        name = str(name).strip()
        if not name:
            raise ValueError('Player name cannot be empty.')
        self._name = name
        self._group = None
        self._score = 0

    @property
    def name(self):
        return self._name

    @property
    def group(self):
        return self._group

    @property
    def score(self):
        return self._score

    def assign_group(self, group):
        if self._group is not None:
            raise ValueError(f'{self._name} already has group {self._group}.')
        if group not in VALID_GROUPS:
            raise ValueError(f'Invalid group: {group!r}')
        self._group = group

    def add_points(self, n):
        if n < 0:
            raise ValueError('Points cannot be negative.')
        self._score += n

    def __str__(self):
        group = self._group if self._group else 'open table'
        return f'{self._name} ({group}, {self._score} pts)'
