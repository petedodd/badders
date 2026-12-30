"""Do the shots, the rules and a whole game work?

Run with:  python3 -m tests.test_match
"""
import random

from badders.court import NET_HEIGHT
from badders.match import Match
from badders.physics import fly, launch
from badders.rules import Score, is_in, serve_is_in
from badders.shots import HIGH_SERVE, LOW_SERVE, SHOTS, hit, with_power

CLEAR, DROP, SMASH, LIFT = SHOTS["1"], SHOTS["2"], SHOTS["3"], SHOTS["4"]
HIGH_BACK, LOW_FRONT, LOW_BACK = (-1, -5, 2.4), (1, -1, 0.6), (0, -5, 0.6)


def test_well_timed_shots_land_where_aimed():
    for shot in (CLEAR, DROP, LIFT):
        for start in (HIGH_BACK, LOW_FRONT, LOW_BACK):
            x, y, _ = hit(shot, start, 1, 1.5)[-1].position
            # The search uses rough time steps, so allow half a metre
            assert abs(x - 1.5) < 0.5 and abs(y - shot.depth) < 0.5, (shot.name, start, x, y)


def test_no_air_shots_still_land_where_aimed_but_are_much_slower():
    for shot in (CLEAR, DROP, LIFT):
        path = hit(shot, HIGH_BACK, 1, 1.5, air=False)
        x, y, _ = path[-1].position
        assert abs(x - 1.5) < 0.5 and abs(y - shot.depth) < 0.5, (shot.name, x, y)
        assert path[0].speed < hit(shot, HIGH_BACK, 1, 1.5)[0].speed


def test_settings_keys():
    match = Match()
    first = match.level
    match.update(1, ["s", "a", "d"])
    assert match.slow and not match.air and match.level != first
    assert abs(match.now - 0.35) < 1e-9   # one slow-motion second
    for _ in range(3):
        match.update(1 / 30, ["d"])
    assert match.level == first           # round all four levels and back again


def test_both_ends_play_the_same_shots():
    x, y, _ = hit(CLEAR, (-1, -5, 2.4), 1, 1)[-1].position
    x2, y2, _ = hit(CLEAR, (1, 5, 2.4), -1, -1)[-1].position
    assert abs(x + x2) < 1e-9 and abs(y + y2) < 1e-9


def test_smash_only_works_from_high_up():
    assert is_in(hit(SMASH, HIGH_BACK, 1, 0)[-1].position, 1)
    assert not is_in(hit(SMASH, LOW_FRONT, 1, 0)[-1].position, 1)


def test_impossible_shot_goes_into_the_net():
    for shot in SHOTS.values():
        assert hit(shot, (0, -0.1, 0.3), 1, 0)[-1].position[1] < 0


def test_very_late_drop_hits_the_net():
    x, y, z = hit(DROP, HIGH_BACK, 1, 0, late=0.15)[-1].position
    assert -1 < y < 0


def test_serves_land_in_the_diagonal_box():
    for facing in (1, -1):
        for court in (1, -1):
            start = (0.95 * court * facing, -2.25 * facing, 1.1)
            for serve in [with_power(s, p) for s in (LOW_SERVE, HIGH_SERVE) for p in (-1, 0, 1)]:
                for nudge in (-0.8, 0, 0.8):
                    path = hit(serve, start, facing, -1.3 * court * facing + nudge)
                    assert serve_is_in(path[-1].position, facing, court), (facing, court, serve.name, nudge)


def test_power_keys_stop_at_soft_and_hard():
    match = Match()
    for key, power in (("k", 1), ("k", 1), ("j", 0), ("j", -1), ("j", -1), ("k", 0)):
        match.update(1 / 30, [key])
        assert match.power == power


def test_more_power_goes_deeper_and_stays_in():
    for shot, start in ((CLEAR, HIGH_BACK), (DROP, HIGH_BACK), (LIFT, LOW_FRONT)):
        soft, normal, hard = (hit(with_power(shot, power), start, 1, 1)[-1].position for power in (-1, 0, 1))
        assert soft[1] < normal[1] < hard[1] and is_in(soft, 1) and is_in(hard, 1), shot.name


def test_a_hard_smash_is_faster_and_stays_in():
    for start in (HIGH_BACK, (0, -3.8, 2.4), (0, -2, 2.4)):
        soft, normal, hard = (hit(with_power(SMASH, power), start, 1, 1) for power in (-1, 0, 1))
        assert soft[0].speed < normal[0].speed < hard[0].speed
        assert is_in(soft[-1].position, 1) and is_in(hard[-1].position, 1), start


def test_power_changes_the_shot_you_play():
    lands = []
    for keys in (["j"], [], ["k"]):
        match = Match()
        while any(player.running for player in match.players.values()) or match.now == 0:
            match.update(1 / 30, [])
        match.update(1 / 30, keys)
        match.update(1 / 30, ["1"])
        assert match.power == 0                # back to normal once you've swung
        while match.state == "serve":
            match.update(1 / 30, [])
        lands.append(match.path[-1].position[1])
    assert lands[0] < lands[1] < lands[2]


def test_power_goes_back_to_normal_after_a_rally_shot():
    random.seed(4)
    match = Match()
    while not (match.state == "rally" and robot(match)):   # serve, then wait for a shot to return
        match.update(1 / 30, [robot(match)] if robot(match) else [])
    match.update(1 / 30, ["k"])
    assert match.power == 1
    match.update(1 / 30, ["4"])
    assert match.power == 0 and match.swing.shot == with_power(LIFT, 1)


def score(yours, theirs):
    result = Score()
    result.points = {1: yours, -1: theirs}
    return result.winner()


def test_scoring():
    assert score(20, 10) is None and score(21, 10) == 1
    assert score(21, 20) is None and score(20, 22) == -1   # must be two clear...
    assert score(30, 29) == 1                              # ...until 30


def test_a_whole_game_can_be_played():
    random.seed(4)
    match = Match()
    for _ in range(100_000):
        match.update(1 / 30, [], 0) if not robot(match) else match.update(1 / 30, [robot(match)], random.choice([-1, 0, 1]))
        if match.state == "over":
            break
    assert match.score.winner(), "the game never finished"
    match.update(1 / 30, ["n"])
    assert match.score.points == {1: 0, -1: 0}


def robot(match):
    """A pretend you: presses a sensible key at nearly the right time."""
    if match.state == "serve" and match.score.server == 1:
        return "1"
    if match.state == "rally" and match.hitter == -1 and match.meeting and match.now + 0.1 > match.meeting.time:
        return "2" if match.meeting.position[2] > 2 else "4"
    return None


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
