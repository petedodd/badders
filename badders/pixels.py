"""A canvas made of real pixels, for terminals that can show pictures (Ghostty, Kitty).

It has the same commands as the braille Canvas, so the rest of the game can't tell the
difference. We draw a picture, then send it to the terminal with the "Kitty graphics
protocol": the picture's bytes, squashed, turned into plain letters, and cut into chunks.
"""
import base64
import math
import zlib

from PIL import Image, ImageDraw

from badders.canvas import Canvas

BACKGROUND = (14, 17, 22)
MOST_PIXELS = 2_100_000   # windows bigger than full HD get a stretched picture, to keep the game quick
SMOOTH = 2                # draw this many times too big, then shrink: that softens the edges
CHUNK = 4096              # the most letters we may send at once

CAN_YOU = "\x1b_Gi=99,s=1,v=1,a=q,t=d,f=24;AAAA\x1b\\"   # ask: can you show pictures?
REMOVE_ALL = "\x1b_Ga=d,d=A,q=2\x1b\\"


class PixelCanvas(Canvas):
    next_picture = 1   # we take turns between pictures 1 and 2

    def __init__(self, columns, rows, cell_size):
        super().__init__(columns, rows)   # words still work just as they did
        width, height = columns * cell_size[0], rows * cell_size[1]
        shrink = min(1, math.sqrt(MOST_PIXELS / (width * height)))
        self.width, self.height = round(width * shrink), round(height * shrink)
        self.image = Image.new("RGB", (self.width * SMOOTH, self.height * SMOOTH), BACKGROUND)
        self.pen = ImageDraw.Draw(self.image)
        self.thickness = max(SMOOTH, round(self.height * SMOOTH / 450))

    def dot(self, x, y, colour):
        self.line(x, y, x + 1, y, colour)

    def line(self, x1, y1, x2, y2, colour):
        self.pen.line([x1 * SMOOTH, y1 * SMOOTH, x2 * SMOOTH, y2 * SMOOTH], colour, self.thickness)

    def picture(self):
        """The finished picture, shrunk to its proper size."""
        return self.image.reduce(SMOOTH)

    def render(self):
        """Everything to print: the words, then the picture to go behind them."""
        new = PixelCanvas.next_picture
        old = PixelCanvas.next_picture = 3 - new
        data = base64.b64encode(zlib.compress(self.picture().tobytes(), 1)).decode()
        chunks = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)]
        # a=T show it, f=24 red-green-blue, o=z squashed, z=-1 behind the words
        about = (f"a=T,f=24,o=z,i={new},s={self.width},v={self.height},"
                 f"c={self.columns},r={self.rows},z=-1,C=1,q=2,")
        out = ["\x1b[?2026h", self.words(), "\x1b[H"]   # 2026: hold still until we've finished
        for i, chunk in enumerate(chunks):
            more = 0 if i == len(chunks) - 1 else 1
            out.append(f"\x1b_G{about if i == 0 else ''}m={more};{chunk}\x1b\\")
        out.append(f"\x1b_Ga=d,d=I,i={old},q=2\x1b\\\x1b[?2026l")   # remove the last picture
        return "".join(out)

    def words(self):
        """Clear every row, then put each letter in its place."""
        out = [f"\x1b[{row + 1}H\x1b[2K" for row in range(self.rows)]
        for (column, row), letter in self.letters.items():
            if letter != " ":
                red, green, blue = self.colours[column, row]
                out.append(f"\x1b[{row + 1};{column + 1}H\x1b[38;2;{red};{green};{blue}m{letter}")
        return "".join(out) + "\x1b[0m"
