"""Moving the view during a game: hold keys to move, or glide to a favourite view."""
import math

from badders.camera import CLOSEST, FURTHEST, Camera

# key: (turn, tilt, distance)
VIEWS = {"p": (0, 9, 13), "c": (41, 17, 14.5)}   # player view, corner view

# key: how fast to change (turn, tilt, distance) each second while it is held
MOVES = {"left": (-90, 0, 0), "right": (90, 0, 0), "up": (0, 45, 0), "down": (0, -45, 0),
         "+": (0, 0, -15), "=": (0, 0, -15), "-": (0, 0, 15)}

AIM_LEFT, AIM_RIGHT = "h", "l"   # as in the vim editor; j and k are power, in match.py

GLIDE = 6   # bigger means the camera catches up faster


class View:
    """`goal` is where we want the camera to be. The camera glides after it."""

    def __init__(self, name="p"):
        self.goal = VIEWS[name]
        self.camera = Camera(*self.goal)

    def update(self, keyboard, dt):
        for key, (turn, tilt, distance) in MOVES.items():
            if keyboard.held(key):
                self.goal = (self.goal[0] + turn * dt,
                             max(0, min(90, self.goal[1] + tilt * dt)),
                             max(CLOSEST, min(FURTHEST, self.goal[2] + distance * dt)))
        # Each frame, cover part of the gap that is left: fast at first, then slowing down
        part = 1 - math.exp(-GLIDE * dt)
        camera, (turn, tilt, distance) = self.camera, self.goal
        turn_gap = (turn - camera.turn + 180) % 360 - 180   # the short way round
        camera.look_from(camera.turn + turn_gap * part,
                         camera.tilt + (tilt - camera.tilt) * part,
                         camera.distance + (distance - camera.distance) * part)

    def aim(self, keyboard):
        """-1, 0 or 1: which way across the court (x) the aiming keys point.

        "Left" means left on the screen, so it flips when we look from the far end.
        """
        across = keyboard.held(AIM_RIGHT) - keyboard.held(AIM_LEFT)
        return across if math.cos(math.radians(self.camera.turn)) >= 0 else -across
