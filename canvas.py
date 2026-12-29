"""Draw dots, lines and words in the terminal.

One braille character holds 8 dots, 2 across and 4 down. Each dot has a number,
and adding up the numbers of the dots we want tells us which character to print:
     1   8
     2  16
     4  32
    64 128
"""
DOT_VALUES = ((1, 8), (2, 16), (4, 32), (64, 128))
BLANK_BRAILLE = 0x2800   # the braille character with no dots


class Canvas:
    def __init__(self, columns, rows):
        self.columns, self.rows = columns, rows           # size in characters
        self.width, self.height = columns * 2, rows * 4   # size in dots
        self.dots = {}      # (column, row) -> dot values added together
        self.letters = {}   # (column, row) -> an ordinary character
        self.colours = {}   # (column, row) -> (red, green, blue)

    def dot(self, x, y, colour):
        """Light one dot. (0, 0) is the top left. Off-screen dots are ignored."""
        x, y = round(x), round(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            cell = (x // 2, y // 4)
            self.dots[cell] = self.dots.get(cell, 0) | DOT_VALUES[y % 4][x % 2]
            self.colours[cell] = colour

    def line(self, x1, y1, x2, y2, colour):
        """Walk from one end to the other, lighting dots on the way."""
        steps = max(1, round(max(abs(x2 - x1), abs(y2 - y1))))
        for i in range(steps + 1):
            part = i / steps   # goes from 0 to 1
            self.dot(x1 + (x2 - x1) * part, y1 + (y2 - y1) * part, colour)

    def text(self, column, row, words, colour):
        """Write words. These are placed by character, not by dot."""
        for i, letter in enumerate(words):
            if 0 <= column + i < self.columns and 0 <= row < self.rows:
                self.letters[column + i, row] = letter
                self.colours[column + i, row] = colour

    def render(self):
        """Turn the whole picture into one string, ready to print."""
        lines = []
        for row in range(self.rows):
            line, current = "", None
            for column in range(self.columns):
                cell = (column, row)
                character = self.letters.get(cell)
                if character is None:
                    character = chr(BLANK_BRAILLE + self.dots[cell]) if cell in self.dots else " "
                if character != " " and self.colours[cell] != current:
                    current = self.colours[cell]
                    line += "\x1b[38;2;%d;%d;%dm" % current   # "change colour" code
                line += character
            lines.append(line + "\x1b[0m")
        return "\r\n".join(lines)
