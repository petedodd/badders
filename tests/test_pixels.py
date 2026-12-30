"""Does the pixel canvas draw, and send its picture correctly?  (Needs Pillow.)

Run with:  python3 -m tests.test_pixels
"""
import base64
import re
import zlib

from badders.camera import Camera
from badders.court import draw_court
from badders.pixels import BACKGROUND, CHUNK, MOST_PIXELS, PixelCanvas


def test_line_is_drawn_with_soft_edges():
    canvas = PixelCanvas(40, 20, (10, 20))
    canvas.line(20, 20, 300, 180, (255, 255, 255))
    colours = {colour for _, colour in canvas.picture().getcolors()}
    assert BACKGROUND in colours
    assert len(colours) > 2   # the in-between shades


def test_huge_windows_are_kept_quick():
    canvas = PixelCanvas(400, 100, (12, 24))
    assert canvas.width * canvas.height <= MOST_PIXELS * 1.01
    assert abs(canvas.width / canvas.height - 2) < 0.01   # not squashed


def test_picture_survives_being_sent():
    canvas = PixelCanvas(120, 38, (10, 20))
    draw_court(canvas, Camera())
    canvas.text(1, 0, "Hi", (255, 255, 255))
    sent = canvas.render()
    chunks = re.findall(r"\x1b_G([^;\x1b]*);([^\x1b]*)\x1b\\", sent)
    assert all(len(data) <= CHUNK for _, data in chunks)
    assert [about[-3:] for about, _ in chunks] == ["m=1"] * (len(chunks) - 1) + ["m=0"]
    received = zlib.decompress(base64.b64decode("".join(data for _, data in chunks)))
    assert received == canvas.picture().tobytes()
    assert "H" in sent.split("\x1b_G")[0]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
