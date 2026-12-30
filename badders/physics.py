"""How a shuttle flies.

Everything is in metres, seconds and metres per second. A position is (x, y, z):
    x = across the court,  y = along the court (net at 0),  z = height
"""
import math
from collections import namedtuple

GRAVITY = 9.81         # how much faster things fall each second (m/s per second)
TERMINAL_SPEED = 6.8   # fastest a shuttle can fall through air (m/s), roughly
TIME_STEP = 0.001      # we work out the flight one thousandth of a second at a time

Moment = namedtuple("Moment", "time position speed")   # one snapshot of the flight


def launch(speed, angle, aim=0):
    """Turn "this fast, this steep" into a velocity (vx, vy, vz). Angles in degrees."""
    angle, aim = math.radians(angle), math.radians(aim)
    along_ground = speed * math.cos(angle)
    return (along_ground * math.sin(aim), along_ground * math.cos(aim), speed * math.sin(angle))


def acceleration(velocity, air=True):
    """How the velocity is changing: gravity pulls down, drag pushes backwards.

    Drag grows with speed SQUARED: twice as fast means four times the drag.
    At terminal speed, drag exactly balances gravity.
    """
    vx, vy, vz = velocity
    speed = math.hypot(vx, vy, vz)
    drag = GRAVITY * speed / TERMINAL_SPEED**2 if air else 0
    return (-drag * vx, -drag * vy, -drag * vz - GRAVITY)


def step(position, velocity, dt=TIME_STEP, air=True):
    """Move time on by a tiny bit. Return the new position and velocity."""
    a = acceleration(velocity, air)
    velocity = tuple(v + change * dt for v, change in zip(velocity, a))
    position = tuple(p + v * dt for p, v in zip(position, velocity))
    return position, velocity


def fly(position, velocity, air=True, dt=TIME_STEP):
    """Follow the shuttle to the floor. Return a list of Moments."""
    time = 0
    path = [Moment(time, position, math.hypot(*velocity))]
    while position[2] > 0:
        position, velocity = step(position, velocity, dt, air)
        time += dt
        path.append(Moment(time, position, math.hypot(*velocity)))
    return path
