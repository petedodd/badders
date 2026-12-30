"""The physics lab: hit a shuttle and see its path from the side.

Run with:  python3 -m badders.lab
"""
import shutil
import time

from badders.canvas import Canvas
from badders.court import BACK_LINE, NET_HEIGHT, SERVICE_LINE
from badders.physics import fly, launch
from badders.terminal import read_key, run

GREEN, GREY, WHITE = (70, 150, 110), (120, 130, 140), (230, 230, 235)
YELLOW, PURPLE = (255, 225, 90), (165, 120, 210)

# key: (name, distance along court, height, speed in m/s, angle)
SHOTS = {
    "1": ("clear", -5.3, 2.4, 62, 48),
    "2": ("drop", -5.3, 2.5, 16, 6),
    "3": ("smash", -3.8, 2.7, 70, -14),
    "4": ("net lift", -1.6, 0.5, 43, 62),
}


def result(path):
    """Did it go over the net, and did it land in?"""
    for moment in path:
        if moment.position[1] >= 0:
            if moment.position[2] < NET_HEIGHT:
                return "NET!"
            return "IN" if path[-1].position[1] <= BACK_LINE else "OUT"
    return "SHORT"


def draw(shot, compare, now):
    """Draw everything. `now` is seconds since the hit, or None for the whole path."""
    name, start, height, speed, angle = shot
    size = shutil.get_terminal_size()
    canvas = Canvas(size.columns, size.lines)
    scale = min(canvas.width / 15, (canvas.height - 16) / 10)   # dots per metre
    floor = canvas.height - 10

    def spot(y, z):   # metres -> dots
        return canvas.width / 2 + y * scale, floor - z * scale

    canvas.line(*spot(-BACK_LINE, 0), *spot(BACK_LINE, 0), GREEN)
    for y in (-BACK_LINE, -SERVICE_LINE, SERVICE_LINE, BACK_LINE):
        canvas.line(*spot(y, 0), *spot(y, -0.2), GREEN)
    canvas.line(*spot(0, 0), *spot(0, NET_HEIGHT), WHITE)

    hit = (0, start, height), launch(speed, angle)
    path, no_air = fly(*hit), fly(*hit, air=False)
    for flight, colour, show in ((no_air, PURPLE, compare), (path, YELLOW, True)):
        if show:
            seen = [m for m in flight if now is None or m.time <= now]
            for moment in seen[::4]:
                canvas.dot(*spot(*moment.position[1:]), colour)
            canvas.dot(*spot(*seen[-1].position[1:]), WHITE)

    end = path[-1]
    canvas.text(1, 0, f"{name}: {speed * 3.6:.0f} km/h at {angle} degrees   {result(path)}", WHITE)
    canvas.text(1, 1, f"with air  lands {end.position[1] - start:5.1f} m away at {end.speed * 3.6:3.0f} km/h after {end.time:.2f} s", YELLOW)
    if compare:
        end = no_air[-1]
        canvas.text(1, 2, f"no air    lands {end.position[1] - start:5.1f} m away at {end.speed * 3.6:3.0f} km/h after {end.time:.2f} s", PURPLE)
    canvas.text(1, canvas.rows - 1, "up/down angle  left/right speed  1-4 shots  space play  a no-air  q quit", GREY)
    print("\x1b[H" + canvas.render(), end="", flush=True)
    return max(path[-1].time, no_air[-1].time if compare else 0)


def main():
    shot, compare, hit_time, size = list(SHOTS["1"]), True, None, None
    while True:
        if size != shutil.get_terminal_size():   # window changed: start with a clean screen
            size = shutil.get_terminal_size()
            print("\x1b[2J", end="")
        now = None if hit_time is None else time.monotonic() - hit_time
        flight_time = draw(shot, compare, now)
        if now is not None and now > flight_time:
            hit_time = None
        key = read_key(0.5 if hit_time is None else 0.02)
        if key == "q":
            return
        elif key in SHOTS:
            shot, hit_time = list(SHOTS[key]), None
        elif key == "up":
            shot[4] = min(89, shot[4] + 1)
        elif key == "down":
            shot[4] = max(-89, shot[4] - 1)
        elif key == "right":
            shot[3] = min(120, shot[3] + 1)
        elif key == "left":
            shot[3] = max(1, shot[3] - 1)
        elif key == "a":
            compare = not compare
        elif key == " ":
            hit_time = time.monotonic()


if __name__ == "__main__":
    run(main)
