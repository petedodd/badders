"""Is our physics right? Compare it with answers we can work out another way.

Run with:  python3 -m tests.test_physics
"""
import math
from badders.physics import GRAVITY, TERMINAL_SPEED, fly, launch


def close(ours, exact, within):
    assert abs(ours - exact) <= within, f"got {ours:.4f}, expected {exact:.4f}"


def test_no_air_matches_the_school_formula():
    speed, angle, height = 20, 40, 2
    vy, vz = speed * math.cos(math.radians(angle)), speed * math.sin(math.radians(angle))
    # Solve  height + vz*t - g*t*t/2 = 0  for the landing time t
    time = (vz + math.sqrt(vz**2 + 2 * GRAVITY * height)) / GRAVITY
    landing = fly((0, 0, height), launch(speed, angle), air=False)[-1]
    close(landing.time, time, within=0.005)
    close(landing.position[1], vy * time, within=0.05)


def test_long_drop_reaches_terminal_speed():
    close(fly((0, 0, 50), (0, 0, 0))[-1].speed, TERMINAL_SPEED, within=0.01)


def test_drop_speeds_up_the_way_maths_says():
    # With drag, a dropped shuttle's exact speed is  terminal * tanh(g*t / terminal)
    for moment in fly((0, 0, 5), (0, 0, 0))[::100]:
        exact = TERMINAL_SPEED * math.tanh(GRAVITY * moment.time / TERMINAL_SPEED)
        close(moment.speed, exact, within=0.01)


def test_drag_makes_a_hit_land_shorter():
    hit = (0, 0, 2), launch(40, 30)
    assert fly(*hit)[-1].position[1] < fly(*hit, air=False)[-1].position[1] / 2


def test_aim_sends_it_sideways():
    x, y, z = fly((0, 0, 2), launch(30, 20, aim=45))[-1].position
    close(x, y, within=0.001)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
