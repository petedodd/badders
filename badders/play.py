"""Practice: the opponent feeds you shots, you run by yourself, and you time the swing.

Run with:  python3 -m badders.play
"""
import random
import shutil

from badders.canvas import Canvas
from badders.court import draw_court
from badders.lab import SHOTS
from badders.look import draw_flight
from badders.physics import fly, launch
from badders.players import SWING_TIME, Player
from badders.terminal import Clock, Keyboard, cell_size, run
from badders.views import VIEWS, View

try:
    from badders import pixels
except ImportError:   # Pillow isn't installed: braille only
    pixels = None

BLUE, RED = (90, 190, 255), (255, 130, 110)
WHITE, YELLOW, GREY = (230, 230, 235), (255, 225, 90), (120, 130, 140)
GOOD_TIMING = 0.15   # seconds early or late that still counts as a hit
PAUSE = 1.5          # seconds between shots

# The lab's full-power smash lands before anyone can react, so practise against a softer one
FEEDS = [shot for shot in SHOTS.values() if shot[0] != "smash"] + [("half-smash", -3.8, 2.7, 40, -6)]


def feed():
    """Pick a random shot from the opponent's end. Return its name and path."""
    name, y, height, speed, angle = random.choice(FEEDS)
    start = (random.uniform(-0.8, 0.8), -y, height)
    vx, vy, vz = launch(speed, angle, random.uniform(-7, 7))
    return name, fly(start, (vx, -vy, vz))   # -vy: towards us


class Practice:
    def __init__(self):
        self.you, self.opponent = Player(0, -3.8, 1, BLUE), Player(0, 3.8, -1, RED)
        self.hits = self.shots = 0
        self.message = "Get ready..."
        self.next_shot()

    def next_shot(self):
        self.name, self.path = feed()
        self.meeting = None         # the Moment you should hit it
        self.now = -PAUSE           # seconds since the opponent hit it (below 0: not yet)
        self.over = False
        x, y, z = self.path[0].position
        self.opponent.contact = (0.35, 0.35, z)
        self.opponent.target = self.opponent.stand_for((x, y, z))
        self.you.target = self.you.home

    def finish(self, message):
        self.over, self.message = True, message
        self.shots += 1

    def update(self, dt, pressed, aim=0):
        before, self.now = self.now, self.now + dt
        if before < -SWING_TIME / 2 <= self.now:
            self.opponent.swing()
        if before < 0 <= self.now:                    # the opponent hits it!
            self.message = self.name
            self.meeting = self.you.plan(self.path)
            self.opponent.target = self.opponent.home
        if " " in pressed and self.you.swing_age is None:
            self.you.swing()
            if self.meeting and not self.over:
                self.judge(self.now + SWING_TIME / 2 - self.meeting.time)
        if not self.over and self.now > self.path[-1].time:
            self.finish("missed" if self.meeting else "too good! nobody could reach that")
        if self.over and self.now > self.path[-1].time + PAUSE:
            self.next_shot()
        self.you.update(dt)
        self.opponent.update(dt)

    def judge(self, late):
        """`late` is how many seconds after the perfect moment you swung."""
        timing = f"{abs(late):.2f} s {'late' if late > 0 else 'early'}"
        if abs(late) <= GOOD_TIMING:
            self.hits += 1
            self.finish(f"HIT!  {timing}")
            self.path = [m for m in self.path if m.time <= self.meeting.time]
        else:
            self.finish(f"missed: {timing}")

    def draw(self, canvas, camera):
        draw_scene(canvas, camera, self.you, self.opponent)
        if self.now >= 0:
            draw_flight(canvas, camera, self.path, YELLOW, self.now)
        canvas.text(1, 0, self.message, WHITE)
        canvas.text(1, 1, f"hits {self.hits} / {self.shots}", GREY)
        canvas.text(1, canvas.rows - 1, "space swing   hold arrows to move view   +/- zoom   p player   c corner   g graphics   q quit", GREY)


def draw_scene(canvas, camera, you, opponent):
    """Draw the court and players, furthest first."""
    near, far = you, opponent
    if 90 < camera.turn < 270:   # looking from the other end, so swap them
        near, far = far, near
    far.draw(canvas, camera)
    draw_court(canvas, camera)
    near.draw(canvas, camera)


def play(game):
    """Run any game that has `update` and `draw`, 30 times a second, until q."""
    view, keyboard, clock, size = View(), Keyboard(), Clock(), None
    use_pixels, notice, notice_time = False, "", 0
    if pixels:
        print(pixels.CAN_YOU, end="", flush=True)
    try:
        while True:
            dt = clock.tick()
            pressed = keyboard.update()
            if "q" in pressed:
                return
            for key in pressed:
                if key in VIEWS:
                    view.goal = VIEWS[key]
            view.update(keyboard, dt)
            game.update(dt, pressed, view.aim(keyboard))

            clear = ""
            if "g" in pressed:
                if not pixels:
                    notice = "Pixel graphics need the Pillow library"
                elif not keyboard.shows_pictures:
                    notice = "This terminal can't show pictures (Ghostty and Kitty can)"
                else:
                    use_pixels = not use_pixels
                    notice = "Pixel graphics" if use_pixels else "Braille graphics"
                    clear = pixels.REMOVE_ALL + "\x1b[2J"
                notice_time = 2
            if size != shutil.get_terminal_size():   # window changed: start with a clean screen
                size, clear = shutil.get_terminal_size(), "\x1b[2J"

            if use_pixels:
                canvas = pixels.PixelCanvas(size.columns, size.lines, cell_size())
            else:
                canvas = Canvas(size.columns, size.lines)
            game.draw(canvas, view.camera)
            notice_time -= dt
            if notice_time > 0:
                canvas.text(1, 3, notice, WHITE)
            print(clear + "\x1b[H" + canvas.render(), end="", flush=True)
    finally:
        if use_pixels:
            print(pixels.REMOVE_ALL, end="", flush=True)


if __name__ == "__main__":
    run(lambda: play(Practice()), hold_keys=True)
