"""The camera: works out where a 3D point appears on a flat screen.

The camera always points at TARGET, just above the middle of the court. We move it with:
    turn     = degrees round the court (0 is behind your player, 180 is behind the opponent)
    tilt     = degrees looking down (0 is level with the floor, 90 is straight down)
    distance = metres away from the target
"""
import math

TARGET = (0, 0, 1.5)
CLOSEST, FURTHEST = 4, 40
NEAREST_VISIBLE = 0.1   # metres in front of the camera


class Camera:
    def __init__(self, turn=0, tilt=9, distance=13):
        self.look_from(turn, tilt, distance)

    def look_from(self, turn, tilt, distance):
        """Put the camera somewhere, keeping tilt and distance sensible."""
        self.turn = turn % 360
        self.tilt = max(0, min(90, tilt))
        self.distance = max(CLOSEST, min(FURTHEST, distance))

    def from_camera(self, point):
        """Describe a point as the camera sees it: metres (right, up, away)."""
        x, y, z = (p - t for p, t in zip(point, TARGET))
        turn, tilt = math.radians(self.turn), math.radians(self.tilt)
        # Going round the court: x and y get mixed together, height stays the same
        right = x * math.cos(turn) + y * math.sin(turn)
        ahead = y * math.cos(turn) - x * math.sin(turn)
        # Looking down: "ahead" and height get mixed together
        up = z * math.cos(tilt) + ahead * math.sin(tilt)
        away = ahead * math.cos(tilt) - z * math.sin(tilt) + self.distance
        return right, up, away

    def to_screen(self, point, canvas):
        """Return the dot (x, y) for a point, or None if it is behind the camera."""
        right, up, away = self.from_camera(point)
        if away < NEAREST_VISIBLE:
            return None
        return self.flatten(right, up, away, canvas)

    def flatten(self, right, up, away, canvas):
        # Perspective: twice as far away looks half the size, so DIVIDE by distance
        size = min(0.7 * canvas.width, 1.1 * canvas.height) / away   # dots per metre
        return canvas.width / 2 + right * size, canvas.height / 2 - up * size

    def line(self, canvas, start, end, colour):
        """Draw a straight line between two 3D points."""
        a, b = self.from_camera(start), self.from_camera(end)
        if a[2] > b[2]:
            a, b = b, a                  # make `a` the end nearest the camera
        if b[2] < NEAREST_VISIBLE:
            return                       # all of it is behind us
        if a[2] < NEAREST_VISIBLE:       # part of it is behind us: trim that part off
            part = (NEAREST_VISIBLE - a[2]) / (b[2] - a[2])
            a = tuple(p + (q - p) * part for p, q in zip(a, b))
        canvas.line(*self.flatten(*a, canvas), *self.flatten(*b, canvas), colour)
