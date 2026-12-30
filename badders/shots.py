"""Hitting the shuttle: choose a shot, then find the speed and angle that make it work.

Inside this file we pretend the hitter is always at the -y end, hitting towards +y.
`turn_round` swaps everything over for the player at the other end.
"""
import math
from collections import namedtuple

from badders.court import NET_HEIGHT, SIDE_LINE
from badders.physics import Moment, fly, launch

# depth = how far past the net to land (metres). A smash has a fixed speed instead.
# step = how much one notch of power adds to the depth (or, for a smash, to the speed in m/s)
Shot = namedtuple("Shot", "name angle depth speed step")
SHOTS = {
    "1": Shot("clear", 44, 5.8, None, 0.5),
    "2": Shot("drop", -6, 1.4, None, 0.7),
    "3": Shot("smash", -30, None, 60, 12),
    "4": Shot("lift", 60, 5.8, None, 0.5),
}
LOW_SERVE = Shot("low serve", 20, 2.5, None, 0.35)
HIGH_SERVE = Shot("high serve", 56, 5.8, None, 0.5)

POWERS = {-1: "soft", 0: "normal", 1: "hard"}

GOOD_TIMING = 0.15   # seconds early or late that still counts as a hit
NET_GAP = 0.2        # try to clear the net by this much
ROUGH = 0.004        # bigger time steps, for quick guesses


def with_power(shot, power):
    """The same shot, hit softer (-1) or harder (1)."""
    if shot.speed:
        return shot._replace(speed=shot.speed + power * shot.step)
    return shot._replace(depth=shot.depth + power * shot.step)


def turn_round(point, facing):
    return point[0] * facing, point[1] * facing, point[2]


def height_at_net(path):
    """How high the shuttle is as it reaches the net, or 0 if it never gets there."""
    for moment in path:
        if moment.position[1] >= 0:
            return moment.position[2]
    return 0


def find_speed(start, angle, aim, depth, air=True):
    """Guess the speed, see where it lands, then halve the range of guesses. Repeat."""
    slow, fast = 1, 120 if air else 30   # with no drag, a gentle hit goes a long way
    for _ in range(12):
        guess = (slow + fast) / 2
        if fly(start, launch(guess, angle, aim), air, ROUGH)[-1].position[1] < depth:
            slow = guess
        else:
            fast = guess
    return guess


def work_out(shot, start, target_x, air=True):
    """Return (speed, angle, aim): the lowest angle, from the shot's own, that clears the net."""
    depth = shot.depth or 5
    aim = math.degrees(math.atan2(target_x - start[0], depth - start[1]))
    speed = shot.speed or 5   # if nothing can clear the net, a gentle hit goes into it
    for angle in range(shot.angle, 80, 3):
        # A straight line is the highest it could go, so skip angles that can't work
        if start[2] - start[1] * math.tan(math.radians(angle)) < NET_HEIGHT + NET_GAP:
            continue
        speed = shot.speed or find_speed(start, angle, aim, depth, air)
        if height_at_net(fly(start, launch(speed, angle, aim), air, ROUGH)) > NET_HEIGHT + NET_GAP:
            break
    return speed, angle, aim


def mistime(speed, angle, aim, late):
    """Swing early and it flies high and left; swing late and it goes low and right."""
    error = late / GOOD_TIMING     # -1 is as early as possible, 1 is as late as possible
    error *= abs(error)            # small mistakes hardly matter, big ones really do
    return speed * (1 - 0.2 * abs(error)), angle - 5 * error, aim + 5 * error


def stop_at_net(path):
    """If the shuttle hits the net, make it drop down on the hitter's side."""
    for i, moment in enumerate(path):
        x, y, z = moment.position
        if y >= 0:
            if z > NET_HEIGHT or abs(x) > SIDE_LINE:
                return path
            fall = fly((x, -0.05, z), (0, -0.5, 0))
            return path[:i] + [Moment(moment.time + m.time, m.position, m.speed) for m in fall]
    return path


def hit(shot, start, facing, target_x, late=0, air=True):
    """Play a shot from `start`. Return the path the shuttle takes."""
    start = turn_round(start, facing)
    swing = mistime(*work_out(shot, start, target_x * facing, air), late)
    path = stop_at_net(fly(start, launch(*swing), air))
    return [Moment(m.time, turn_round(m.position, facing), m.speed) for m in path]
