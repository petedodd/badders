"""Look round the 3D court and watch shots from anywhere.

Run with:  python3 -m badders.look
"""
import shutil
import time

from badders.camera import Camera
from badders.canvas import Canvas
from badders.court import draw_court
from badders.lab import SHOTS, result
from badders.physics import fly, launch
from badders.terminal import read_key, run
from badders.views import VIEWS

WHITE, YELLOW, PURPLE = (230, 230, 235), (255, 225, 90), (165, 120, 210)
GREY, SHADOW = (120, 130, 140), (110, 100, 50)
START_X, AIM = -1, 8   # hit from a bit left of centre, aiming a bit right

# key: how much to change (turn, tilt, distance)
MOVES = {"left": (-3, 0, 0), "right": (3, 0, 0), "up": (0, 2, 0), "down": (0, -2, 0),
         "+": (0, 0, -1), "=": (0, 0, -1), "-": (0, 0, 1)}


def draw_flight(canvas, camera, path, colour, now):
    """Draw the path so far. `now` is seconds since the hit, or None for all of it."""
    seen = [m.position for m in path if now is None or m.time <= now]
    points = seen[::20] + [seen[-1]]
    for a, b in zip(points, points[1:]):
        camera.line(canvas, (a[0], a[1], 0), (b[0], b[1], 0), SHADOW)   # shadow on the floor
    for a, b in zip(points, points[1:]):
        camera.line(canvas, a, b, colour)
    x, y, z = seen[-1]   # the shuttle itself: a small cross, drawn bigger than life
    camera.line(canvas, (x, y, z - 0.12), (x, y, z + 0.12), WHITE)
    camera.line(canvas, (x - 0.12, y, z), (x + 0.12, y, z), WHITE)


def main():
    camera, size = Camera(*VIEWS["p"]), None
    shot, compare, hit_time = "1", False, None
    flights = {}
    for key, (name, y, height, speed, angle) in SHOTS.items():
        hit = (START_X, y, height), launch(speed, angle, AIM)
        flights[key] = fly(*hit), fly(*hit, air=False)

    while True:
        if size != shutil.get_terminal_size():   # window changed: start with a clean screen
            size = shutil.get_terminal_size()
            print("\x1b[2J", end="")
        path, no_air = flights[shot]
        now = None if hit_time is None else time.monotonic() - hit_time
        if now is not None and now > path[-1].time:
            now = hit_time = None

        canvas = Canvas(size.columns, size.lines)
        draw_court(canvas, camera)
        if compare:
            draw_flight(canvas, camera, no_air, PURPLE, now)
        draw_flight(canvas, camera, path, YELLOW, now)
        canvas.text(1, 0, f"{SHOTS[shot][0]}   {result(path)}", WHITE)
        canvas.text(1, 1, f"turn {camera.turn:.0f}  tilt {camera.tilt:.0f}  distance {camera.distance:.1f} m", GREY)
        canvas.text(1, canvas.rows - 1, "arrows move  +/- zoom  p player  c corner  1-4 shots  space play  a no-air  q quit", GREY)
        print("\x1b[H" + canvas.render(), end="", flush=True)

        key = read_key(0.5 if hit_time is None else 0.02)
        if key == "q":
            return
        elif key in VIEWS:
            camera.look_from(*VIEWS[key])
        elif key in MOVES:
            turn, tilt, distance = MOVES[key]
            camera.look_from(camera.turn + turn, camera.tilt + tilt, camera.distance + distance)
        elif key in SHOTS:
            shot, hit_time = key, None
        elif key == "a":
            compare = not compare
        elif key == " ":
            hit_time = time.monotonic()


if __name__ == "__main__":
    run(main)
