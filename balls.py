"""Abstract ball and concrete cue, solid, stripe and eight-ball types."""

from abc import ABC, abstractmethod
from config import FRICTION
from vector import Vector
STOP_THRESHOLD = 1e-06

class Ball(ABC):

    def __init__(self, number, position):
        self._number = number
        self._position = position
        self._velocity = Vector(0, 0)
        self._pocketed_flag = False

    @property
    def number(self):
        return self._number

    @property
    def position(self):
        return self._position

    @position.setter
    def position(self, value):
        self._position = value

    @property
    def velocity(self):
        return self._velocity

    @velocity.setter
    def velocity(self, value):
        self._velocity = value

    @property
    def pocketed(self):
        return self._pocketed_flag

    def move(self, dt):
        self._position = self._position + self._velocity * dt

    def slow_down(self, dt):
        length = self._velocity.length()
        reduction = FRICTION * dt
        if length <= reduction:
            self._velocity = Vector(0, 0)
        else:
            self._velocity = self._velocity * ((length - reduction) / length)

    def is_moving(self):
        return self._velocity.length() > STOP_THRESHOLD

    def pocket(self):
        self._pocketed_flag = True
        self._velocity = Vector(0, 0)

    @abstractmethod
    def ball_group(self):
        pass

    def __repr__(self):
        return f'{type(self).__name__}({self._number}, {self._position})'

def _validate(number, values, name):
    if number not in values:
        raise ValueError(f'{name}: ball number {number} is invalid.')

class CueBall(Ball):

    def __init__(self, number, position):
        _validate(number, (0,), 'CueBall')
        super().__init__(number, position)

    def ball_group(self):
        return 'cue'

    def respot(self, position):
        self._position = position
        self._velocity = Vector(0, 0)
        self._pocketed_flag = False

class SolidBall(Ball):

    def __init__(self, number, position):
        _validate(number, range(1, 8), 'SolidBall')
        super().__init__(number, position)

    def ball_group(self):
        return 'solid'

class EightBall(Ball):

    def __init__(self, number, position):
        _validate(number, (8,), 'EightBall')
        super().__init__(number, position)

    def ball_group(self):
        return 'eight'

class StripeBall(Ball):

    def __init__(self, number, position):
        _validate(number, range(9, 16), 'StripeBall')
        super().__init__(number, position)

    def ball_group(self):
        return 'stripe'
