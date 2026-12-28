"""2D vector arithmetic. Operations return new vectors."""

import math

class Vector:

    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)
    __rmul__ = __mul__

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return math.isclose(self.x, other.x, abs_tol=1e-09) and math.isclose(self.y, other.y, abs_tol=1e-09)
    __hash__ = None

    def __repr__(self):
        return f'Vector({self.x}, {self.y})'

    def length(self):
        return math.hypot(self.x, self.y)

    def normalized(self):
        n = self.length()
        if n == 0:
            return Vector(0, 0)
        return Vector(self.x / n, self.y / n)

    def dot(self, other):
        return self.x * other.x + self.y * other.y
