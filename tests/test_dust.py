"""Does the dust fly, settle and fade, and only for shots that land in?

Run with:  python3 -m tests.test_dust
"""
import random

from badders.camera import Camera
from badders.dust import LIFE, Dust
from badders.match import Match
from badders.shots import SHOTS, hit

CLEAR, SMASH = SHOTS["1"], SHOTS["3"]


def middle(dust, i):
    return sum(speck[0][i] for speck in dust.specks) / len(dust.specks)


def test_dust_rises_then_disappears():
    random.seed(1)
    dust = Dust(hit(CLEAR, (0, -5, 2.4), 1, 0))
    highest = 0
    for _ in range(round(LIFE * 30) + 1):
        dust.update(1 / 30)
        highest = max([highest] + [speck[0][2] for speck in dust.specks])
        assert all(speck[0][2] >= 0 for speck in dust.specks)   # never under the floor
    assert 0.3 < highest < 2 and not dust.specks


def test_a_smash_kicks_up_more_dust_and_it_sprays_forward():
    random.seed(1)
    clear, smash = hit(CLEAR, (0, -2, 2.4), 1, 0), hit(SMASH, (0, -2, 2.4), 1, 0)
    soft, big = Dust(clear), Dust(smash)
    assert len(big.specks) > 1.3 * len(soft.specks)
    for dust in (soft, big):
        dust.update(0.2)
    assert middle(big, 1) - smash[-1].position[1] > middle(soft, 1) - clear[-1].position[1] + 0.1


def test_dust_beyond_the_net_depends_on_the_view():
    dust = Dust(hit(CLEAR, (0, -5, 2.4), 1, 0))     # lands at the opponent's end
    assert dust.is_far(Camera(turn=0)) and not dust.is_far(Camera(turn=180))


def landed(target_x, keys=("e",)):
    match = Match()
    match.update(0, keys)
    match.state, match.serving, match.hitter = "rally", False, 1
    match.path = hit(CLEAR, (0, -5, 2.4), 1, target_x)
    match.land()
    return match


def test_only_a_winner_kicks_up_dust():
    match = landed(1)
    assert match.dust and match.score.points[1] == 1
    match.start_rally()
    assert not match.dust                  # swept up for the next rally
    assert not landed(4).dust              # out: no dust


def test_dust_is_off_until_you_press_e():
    assert not landed(1, keys=()).dust
    match = landed(1)
    match.update(0, ["e"])
    assert not match.effects and not match.dust     # off again: the dust goes straight away


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
