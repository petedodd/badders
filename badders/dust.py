"""A puff of dust, kicked up when a winning shot hits the floor.

Real courts are cleaner than this! Change the numbers below to experiment.
"""

import math
import random

from badders.physics import TERMINAL_SPEED

SPECKS = 45  # how many specks for a gentle landing (a fast smash makes more)
OUT, UP = 2.6, 3.2  # fastest a speck sets off, outwards and upwards (m/s)
CARRY = 0.25  # how much of the shuttle's own sideways speed the dust keeps
DRAG = 3  # bigger means the dust slows down sooner
FALL = 3  # dust floats, so it falls more gently than GRAVITY (m/s per second)
SPECK = 0.07  # how tall a speck is drawn, in metres
LIFE = 2  # the longest a speck lasts, in seconds
BRIGHT, DIM = (235, 205, 150), (60, 52, 42)  # dust fades from one colour to the other


class Dust:
    def __init__(self, path):
        """`path` is the flight that has just ended: its last two Moments give the direction."""
        before, end = path[-2:]
        time = end.time - before.time
        drift = [
            CARRY * (b - a) / time
            for a, b in zip(before.position[:2], end.position[:2])
        ]
        size = (
            end.speed / TERMINAL_SPEED
        )  # about 1 for a clear, nearly 2 for a big smash
        self.age, self.spot = 0, end.position
        self.specks = []  # each is [position, velocity, life]
        for _ in range(round(SPECKS * size)):
            way, out = random.uniform(0, 2 * math.pi), random.uniform(0.2, OUT) * size
            velocity = [
                out * math.cos(way) + drift[0],
                out * math.sin(way) + drift[1],
                random.uniform(0.3, UP) * size,
            ]
            self.specks.append(
                [
                    [end.position[0], end.position[1], 0],
                    velocity,
                    random.uniform(0.4, 1) * LIFE,
                ]
            )

    def update(self, dt):
        self.age += dt
        self.specks = [speck for speck in self.specks if speck[2] > self.age]
        keep = math.exp(-DRAG * dt)  # the part of its speed a speck still has
        for position, velocity, _ in self.specks:
            velocity[2] -= FALL * dt
            for i in range(3):
                velocity[i] *= keep
                position[i] += velocity[i] * dt
            position[2] = max(0, position[2])  # settle on the floor

    def draw(self, canvas, camera):
        for (x, y, z), _, life in self.specks:
            faded = self.age / life  # 0 is new, 1 is gone
            colour = tuple(round(b + (d - b) * faded) for b, d in zip(BRIGHT, DIM))
            camera.line(canvas, (x, y, z), (x, y, z + SPECK), colour)

    def is_far(self, camera):
        """Is it beyond the net, as the camera sees it? Then draw it first, behind everything."""
        return camera.from_camera(self.spot)[2] > camera.from_camera((0, 0, 0))[2]
