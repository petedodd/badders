"""Do the players, the moving view and the keyboard behave?

Run with:  python3 -m tests.test_players
"""
import math
import random

from badders.play import feed
from badders.players import SWING_TIME, TOP_SPEED, Player
from badders.terminal import Keyboard
from badders.views import View


def new_player():
    return Player(0, -3.8, 1, (0, 0, 0))


def test_running_is_never_faster_than_top_speed():
    player = new_player()
    player.target = (2, -6)
    for _ in range(10):
        before = player.x, player.y
        player.update(0.03)
        assert math.dist(before, (player.x, player.y)) <= TOP_SPEED * 0.03 + 1e-9


def test_racket_meets_the_shuttle():
    random.seed(1)
    reached = 0
    for _ in range(100):
        player = new_player()
        meeting = player.plan(feed()[1])
        if not meeting:
            continue
        reached += 1
        player.update(meeting.time - SWING_TIME / 2)   # run...
        player.swing()                                 # ...and swing
        player.update(SWING_TIME / 2)
        racket = player.place(*player.racket_head())
        assert math.dist(racket, meeting.position) < 0.01
    print(f"      (reached {reached} of 100 feeds)")
    assert reached > 95


class Hands:
    """Pretend keyboard with some keys held down."""
    def __init__(self, *keys):
        self.keys = keys

    def held(self, key):
        return key in self.keys


def test_view_glides_the_short_way_round():
    view = View()
    view.camera.turn, view.goal = 350, (10, 9, 13)
    view.update(Hands(), 0.03)
    assert view.camera.turn > 350 or view.camera.turn < 10
    for _ in range(100):
        view.update(Hands(), 0.03)
    assert abs(view.camera.turn - 10) < 0.1


def test_holding_an_arrow_moves_the_view():
    view = View()
    for _ in range(30):
        view.update(Hands("right"), 1 / 30)
    assert 60 < view.camera.turn < 90


def test_h_and_l_aim_left_and_right_as_you_see_it():
    view = View()
    assert view.aim(Hands("h")) == -1 and view.aim(Hands("l")) == 1 and view.aim(Hands()) == 0
    view.camera.turn = 180   # from the far end, left and right swap over
    assert view.aim(Hands("h")) == 1 and view.aim(Hands("l")) == -1


def test_new_terminals_hold_until_release():
    keys = Keyboard()
    assert keys.understand("\x1b[?11u\x1b[C\x1b[32u", 0) == ["right", " "]
    assert keys.understand("\x1b[1;1:2C", 5) == [] and keys.held("right")   # a repeat isn't a new press
    keys.understand("\x1b[1;1:3C", 6)
    assert not keys.held("right") and keys.held(" ")
    keys.understand("\x1b[O", 7)   # switched window: let go of everything
    assert not keys.held(" ")


def test_every_plus_and_minus_key_zooms():
    # main -, main =, shift and =, number pad -, number pad +
    for code, direction in (("45", 1), ("61", -1), ("61;2", -1), ("57412", 1), ("57413", -1)):
        keys, view = Keyboard(), View()
        keys.understand(f"\x1b[?11u\x1b[{code}u", 0)
        before = view.camera.distance
        for _ in range(15):
            view.update(keys, 1 / 30)
        assert (view.camera.distance - before) * direction > 3, code


def test_old_terminals_hold_for_a_moment():
    keys = Keyboard()
    assert keys.understand("\x1b[C", 0) == ["right"] and keys.held("right")
    assert keys.understand("", 0.5) == [] and not keys.held("right")
    assert keys.understand("\x1b[", 1) == [] and keys.understand("A", 1.01) == ["up"]


def test_keyboard_understands_the_answer_about_pictures():
    keys = Keyboard()
    assert keys.understand("\x1b_Gi=99;O", 0) == [] and not keys.shows_pictures   # half an answer
    assert keys.understand("K\x1b\\q", 0) == ["q"] and keys.shows_pictures
    assert Keyboard().understand("\x1b_Gi=99;ENOTSUP:no\x1b\\", 0) == []


def test_ctrl_c_still_quits():
    try:
        Keyboard().understand("\x1b[99;5u", 0)
    except KeyboardInterrupt:
        return
    assert False, "Ctrl+C was ignored"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
