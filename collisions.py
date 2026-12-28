"""Abstract collision protocol and elastic rail / ball collision implementations."""

from abc import ABC, abstractmethod
from config import BALL_RADIUS

class Collision(ABC):

    @abstractmethod
    def detect(self, *objects):
        pass

    @abstractmethod
    def resolve(self, *objects):
        pass

class RailCollision(Collision):

    def detect(self, ball, table):
        r = BALL_RADIUS
        p, v = (ball.position, ball.velocity)
        rails = []
        if p.x - r < 0 and v.x < 0:
            rails.append('left')
        if p.x + r > table.width and v.x > 0:
            rails.append('right')
        if p.y - r < 0 and v.y < 0:
            rails.append('top')
        if p.y + r > table.height and v.y > 0:
            rails.append('bottom')
        return rails

    def resolve(self, ball, table):
        from vector import Vector
        r = BALL_RADIUS
        for rail in self.detect(ball, table):
            p, v = (ball.position, ball.velocity)
            if rail == 'left':
                ball.position, ball.velocity = (Vector(r, p.y), Vector(-v.x, v.y))
            elif rail == 'right':
                ball.position, ball.velocity = (Vector(table.width - r, p.y), Vector(-v.x, v.y))
            elif rail == 'top':
                ball.position, ball.velocity = (Vector(p.x, r), Vector(v.x, -v.y))
            elif rail == 'bottom':
                ball.position, ball.velocity = (Vector(p.x, table.height - r), Vector(v.x, -v.y))

class BallCollision(Collision):

    def detect(self, a, b):
        return (b.position - a.position).length() <= 2 * BALL_RADIUS

    def resolve(self, a, b):
        n = (b.position - a.position).normalized()
        v = (a.velocity - b.velocity).dot(n)
        if v <= 0:
            return False
        a.velocity = a.velocity - n * v
        b.velocity = b.velocity + n * v
        overlap = 2 * BALL_RADIUS - (b.position - a.position).length()
        if overlap > 0:
            a.position = a.position - n * (overlap / 2)
            b.position = b.position + n * (overlap / 2)
        return True
