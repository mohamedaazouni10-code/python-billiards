"""Shared game controller used by the desktop UI and video renderer."""
import math
from config import DT, BALL_RADIUS
from cue import Cue
from engine import PhysicsEngine, MAX_STEPS
from match import Match
from player import Player
from shot import Shot
from table import Table
from vector import Vector

class GameSession:
    def __init__(self, names=("Player 1", "Player 2")):
        self.names = names
        self.reset()

    def reset(self):
        self.table = Table()
        self.match = Match(Player(self.names[0]), Player(self.names[1]), self.table, Cue(), PhysicsEngine())
        self.angle = 0.0
        self.power = 70
        self.state = "aim"
        self.shot = None
        self.ticks = 0
        self.shot_count = 0
        self.last_result = None
        self.messages = ["Opening break — aim and take your shot."]
        self.history = []
        self._accumulator = 0.0

    def aim(self, x, y):
        if self.state == "aim":
            q = self.table.cue_ball.position
            if abs(x-q.x)+abs(y-q.y)>0.01:
                self.angle = math.degrees(math.atan2(y-q.y,x-q.x)) % 360

    def set_power(self, value):
        if self.state == "aim" and math.isfinite(value):
            self.power = max(0, min(100, round(value)))

    def shoot(self, angle=None, power=None):
        if self.state != "aim":
            return False
        if angle is not None:
            if not math.isfinite(angle):
                return False
            self.angle = angle % 360
        if power is not None:
            self.set_power(power)
        if self.power == 0:
            self.messages = ["Increase power before shooting."]
            return False
        self.match.launch(self.angle, self.power)
        self.shot = Shot()
        self.ticks = 0
        self._accumulator = 0.0
        self.state = "rolling"
        self.messages = ["Shot in progress — waiting for the balls to stop."]
        return True

    def update(self, seconds):
        if self.state != "rolling":
            return
        self._accumulator += min(max(seconds, 0), 0.25)
        while self._accumulator + 1e-10 >= DT and self.state == "rolling":
            self._accumulator -= DT
            self.match.engine.step(self.table, DT, self.shot)
            self.ticks += 1
            if self.match.engine.all_stopped(self.table) or self.ticks >= MAX_STEPS:
                if self.ticks >= MAX_STEPS:
                    for ball in self.table.balls:
                        ball.velocity = Vector()
                shooter = self.match.current_player.name
                self.last_result = self.match.conclude(self.shot)
                self.shot_count += 1
                self.state = "finished" if self.match.finished else "aim"
                self.messages = self.last_result.messages or ["No scoring ball pocketed. Turn passes."]
                self.history.insert(0, (shooter, self.last_result.foul, tuple(b.number for b in self.shot.pocketed_balls)))
                self.history = self.history[:8]

    def aim_distance(self):
        """Distance to first ball or cushion; no speculative bounce prediction."""
        q = self.table.cue_ball.position
        a = math.radians(self.angle)
        dx,dy = math.cos(a),math.sin(a)
        r=BALL_RADIUS
        limits=[]
        if dx > 1e-8: limits.append((self.table.width-r-q.x)/dx)
        elif dx < -1e-8: limits.append((r-q.x)/dx)
        if dy > 1e-8: limits.append((self.table.height-r-q.y)/dy)
        elif dy < -1e-8: limits.append((r-q.y)/dy)
        best=min([max(0,x) for x in limits] or [800])
        for b in self.table.balls:
            if b.pocketed or b is self.table.cue_ball: continue
            vx,vy=b.position.x-q.x,b.position.y-q.y
            proj=vx*dx+vy*dy
            disc=(2*r)**2-(vx*vx+vy*vy-proj*proj)
            if disc>=0 and proj>=0:
                t=proj-math.sqrt(disc)
                if 0<=t<best: best=t
        return best
