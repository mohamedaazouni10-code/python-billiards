"""Angle and power validation and conversion into initial velocity."""

import math
from config import SPEED_PER_POWER
from vector import Vector

class Cue:

    def __init__(self, angle=0, power=50):
        self._angle = 0
        self._power = 0
        self.angle = angle
        self.power = power

    @property
    def angle(self):
        return self._angle

    @angle.setter
    def angle(self, value):
        if not math.isfinite(value):
            raise ValueError("Angle must be finite.")
        self._angle = value % 360

    @property
    def power(self):
        return self._power

    @power.setter
    def power(self, value):
        if not math.isfinite(value):
            raise ValueError("Power must be finite.")
        self._power = max(0, min(100, value))

    def strike(self, cue_ball, angle, power):
        self.angle = angle
        self.power = power
        rad = math.radians(self._angle)
        direction = Vector(math.cos(rad), math.sin(rad))
        cue_ball.velocity = direction * (self._power * SPEED_PER_POWER)
