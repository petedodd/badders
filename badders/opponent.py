"""How the computer player thinks."""
import random
from collections import namedtuple

from badders.shots import HIGH_SERVE, LOW_SERVE, SHOTS

# speed = how fast it runs, in m/s (yours is TOP_SPEED in players.py)
# timing_error = typical seconds early or late: smaller is a better player
# spots_the_gap = how often it aims away from you (1 would be always)
Level = namedtuple("Level", "name speed timing_error spots_the_gap")
LEVELS = [
    Level("easy", 3.5, 0.11, 0.3),
    Level("medium", 4, 0.09, 0.6),
    Level("hard", 5, 0.07, 0.8),
    Level("expert", 6, 0.04, 0.9),
]

CLEAR, DROP, SMASH, LIFT = SHOTS["1"], SHOTS["2"], SHOTS["3"], SHOTS["4"]


def timing(level):
    """Usually close to perfect, now and then well off (a bell curve)."""
    return random.gauss(0, level.timing_error)


def choose_shot(shuttle, you, level, air=True):
    """Pick a shot and where across the court to aim it."""
    x, y, height = shuttle
    if height > 2 and not air and y > 2:   # with no drag, a smash from here flies out
        shot = random.choice([DROP, CLEAR])
    elif height > 2:          # high enough to attack
        shot = random.choices([SMASH, DROP, CLEAR], weights=[3, 3, 4])[0]
    elif y < 3:               # low, near the net
        shot = random.choice([DROP, LIFT])
    else:                     # low, near the back
        shot = random.choice([CLEAR, LIFT])
    target = random.uniform(0.5, 1.8)
    if random.random() < level.spots_the_gap:
        side = -1 if you.x > 0 else 1
    else:
        side = random.choice([-1, 1])
    return shot, target * side


def choose_serve():
    return random.choice([LOW_SERVE, HIGH_SERVE])
