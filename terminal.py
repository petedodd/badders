"""Talking to the terminal: reading keys, and tidying up when we finish."""
import fcntl
import math
import os
import re
import select
import struct
import sys
import termios
import time
import tty

ARROWS = {b"\x1b[A": "up", b"\x1b[B": "down", b"\x1b[C": "right", b"\x1b[D": "left"}


def cell_size():
    """How many pixels wide and tall one character is (a guess if we can't find out)."""
    answer = fcntl.ioctl(sys.stdout, termios.TIOCGWINSZ, bytes(8))
    rows, columns, width, height = struct.unpack("HHHH", answer)
    if not (rows and columns and width and height):
        return 10, 20
    return width / columns, height / rows


def read_key(wait):
    """Return the key pressed, or None if nothing happens for `wait` seconds."""
    keyboard = sys.stdin.fileno()
    if not select.select([keyboard], [], [], wait)[0]:
        return None
    key = os.read(keyboard, 1)
    if key == b"\x1b" and select.select([keyboard], [], [], 0.01)[0]:
        key += os.read(keyboard, 2)   # arrow keys arrive as three characters
    return ARROWS.get(key, key.decode(errors="ignore"))


class Keyboard:
    """Knows which keys were just pressed and which are being HELD down.

    Newer terminals (Ghostty, Kitty...) tell us when a key is let go. Older ones only
    repeat the letter, so there we count a key as held for a moment after each repeat.
    """
    # ESC [ number ; modifiers : event letter      (event 3 means "let go")
    MESSAGE = re.compile(r"\x1b\[(\??\d*)[:\d]*(?:;(\d*)(?::(\d))?)?[;:\d]*([A-Za-z~])")
    PICTURES = re.compile(r"\x1b_G([^\x1b]*)\x1b\\")   # the answer to "can you show pictures?"
    NAMES = {"A": "up", "B": "down", "C": "right", "D": "left"}
    # Number pad keys have codes of their own: 0-9 start at 57399, then come - and +
    NUMBER_PAD = {57399 + n: str(n) for n in range(10)} | {57412: "-", 57413: "+"}
    MOMENT = 0.1   # seconds

    def __init__(self):
        self.held_until = {}        # key -> the time we stop counting it as held
        self.sees_release = False   # does this terminal tell us when keys are let go?
        self.shows_pictures = False
        self.unread = ""

    def update(self):
        """Read everything typed since last time. Return the keys newly pressed."""
        typed = b""
        while select.select([sys.stdin], [], [], 0)[0]:
            new = os.read(sys.stdin.fileno(), 1024)
            if not new:
                break
            typed += new
        return self.understand(typed.decode(errors="ignore"), time.monotonic())

    def understand(self, typed, now):
        self.held_until = {k: t for k, t in self.held_until.items() if t > now}
        text, pressed = self.unread + typed, []
        self.unread = ""
        while text:
            message, pictures = self.MESSAGE.match(text), self.PICTURES.match(text)
            if pictures:
                self.shows_pictures = pictures.group(1).endswith(";OK")
                text = text[pictures.end():]
                continue
            if message:
                text = text[message.end():]
                number, modifiers, event, letter = message.groups()
                if number.startswith("?"):            # the answer to "can you do this?"
                    self.sees_release = "NVIM" not in os.environ   # Neovim says yes, but never tells us
                    continue
                if letter == "O":                     # we switched to another window
                    self.held_until = {}
                    continue
                key = self.NAMES.get(letter)
                if letter == "u" and number:
                    key = self.NUMBER_PAD.get(int(number)) or chr(int(number))
                if key == "c" and int(modifiers or 1) - 1 & 4:
                    raise KeyboardInterrupt           # Ctrl+C
            elif re.fullmatch(r"\x1b(\[[?;:\d]*|_[^\x1b]*\x1b?)?", text):
                self.unread = text                    # half a message: wait for the rest
                break
            else:
                key, event, text = text[0], None, text[1:]
            if key is None or key == "\x1b":
                continue
            if event == "3":
                self.held_until.pop(key, None)
            else:
                if event != "2" and key not in self.held_until:
                    pressed.append(key)
                self.held_until[key] = math.inf if self.sees_release else now + self.MOMENT
        return pressed

    def held(self, key):
        return key in self.held_until


class Clock:
    """Keeps the game at a steady number of pictures (frames) each second."""

    def __init__(self, frames_per_second=30):
        self.frame = 1 / frames_per_second
        self.last = time.monotonic()

    def tick(self):
        """Wait until the next frame is due. Return the seconds since the last one."""
        time.sleep(max(0, self.last + self.frame - time.monotonic()))
        now = time.monotonic()
        passed, self.last = now - self.last, now
        return min(passed, 0.1)   # after a long pause, don't make a giant jump


def run(program, hold_keys=False):
    """Run a full-screen program, then put the terminal back how it was."""
    if not sys.stdin.isatty():
        sys.exit("This needs to run in a terminal.")
    settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setcbreak(sys.stdin)                 # get keys straight away, without Enter
        print("\x1b[?1049h\x1b[?25l", end="")    # separate screen, hide the cursor
        if hold_keys:   # ask to be told about key releases and window switches
            print("\x1b[>11u\x1b[?u\x1b[?1004h", end="", flush=True)
        program()
    except KeyboardInterrupt:                    # Ctrl+C is fine too
        pass
    finally:
        if hold_keys:
            print("\x1b[?1004l\x1b[<u", end="", flush=True)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        print("\x1b[?25h\x1b[?1049l", end="", flush=True)
