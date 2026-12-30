"""The `badders` command: choose which program to run.

Run with:  badders            (once installed)
      or:  python3 -m badders (from this folder)
"""
import argparse

from badders import __version__, lab, look
from badders.match import Match
from badders.play import Practice, play
from badders.terminal import run

PROGRAMS = {
    "match": "a full game against the computer (the default)",
    "practice": "the opponent feeds you shots and you time the swing",
    "look": "watch shots from any angle",
    "lab": "the physics lab: change speed and angle, compare air with no air",
}


def main():
    parser = argparse.ArgumentParser(
        prog="badders", description="Badminton in the terminal.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="programs:\n" + "\n".join(f"  {name:10}{what}" for name, what in PROGRAMS.items()))
    parser.add_argument("program", nargs="?", default="match", choices=PROGRAMS, metavar="program",
                        help="one of: " + ", ".join(PROGRAMS))
    parser.add_argument("--version", action="version", version=f"badders {__version__}")
    program = parser.parse_args().program

    if program == "lab":
        run(lab.main)
    elif program == "look":
        run(look.main)
    elif program == "practice":
        run(lambda: play(Practice()), hold_keys=True)
    else:
        run(lambda: play(Match()), hold_keys=True)


if __name__ == "__main__":
    main()
