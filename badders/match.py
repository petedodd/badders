"""A full game of singles against the computer.

Run with:  python3 -m badders.match
"""
from collections import namedtuple

from badders import opponent as brain
from badders.dust import Dust
from badders.look import draw_flight
from badders.physics import Moment
from badders.play import BLUE, GREY, RED, WHITE, YELLOW, draw_scene, play
from badders.players import STAND_OFF, SWING_TIME, Player
from badders.rules import Score, is_in, serve_is_in
from badders.shots import GOOD_TIMING, HIGH_SERVE, LOW_SERVE, POWERS, SHOTS, hit, with_power
from badders.terminal import run

SERVE_HEIGHT = 1.1    # the rules say below 1.15 m
AIM_WIDTH = 1.9       # how far from the middle h and l aim
OUT_BY = 0.2          # the opponent leaves shots going out by more than this
PAUSE = 2             # seconds between rallies
SLOW = 0.35           # slow motion runs at this fraction of normal speed

# A swing that has started: when it meets the shuttle, and what happens then
Swing = namedtuple("Swing", "time shot target_x late")


class Match:
    def __init__(self):
        self.players = {1: Player(0, -3.8, 1, BLUE), -1: Player(0, 3.8, -1, RED)}
        self.slow, self.air = False, True
        self.effects = False        # dust when a winner lands
        self.power = 0              # -1 soft, 0 normal, 1 hard: back to normal after each shot
        self.set_level(brain.LEVELS[1])
        self.new_game()

    def set_level(self, level):
        self.level = level
        self.players[-1].speed = level.speed

    def change_settings(self, pressed):
        if "s" in pressed:
            self.slow = not self.slow
        if "a" in pressed:
            self.air = not self.air      # counts from the next hit
        if "e" in pressed:
            self.effects = not self.effects
            self.dust = None
        if "d" in pressed:
            place = brain.LEVELS.index(self.level) + 1
            self.set_level(brain.LEVELS[place % len(brain.LEVELS)])   # after the last, back to the first

    def change_power(self, pressed):
        """k is harder and j is softer (up and down, as in the vim editor)."""
        change = ("k" in pressed) - ("j" in pressed)
        self.power = max(-1, min(1, self.power + change))

    def powered(self, shot):
        """Your shot with the power you chose, which then goes back to normal."""
        shot, self.power = with_power(shot, self.power), 0
        return shot

    def new_game(self):
        self.score = Score()
        self.message = "New game!"
        self.start_rally()

    def start_rally(self):
        """Send both players to their places for the serve."""
        self.state = "serve"        # then "rally", then "point"; "over" at the end
        self.now = 0                # seconds since the last hit
        self.swing = self.dust = None
        self.serving = True         # is the shuttle in the air a serve?
        server, self.court = self.score.server, self.score.service_court()
        self.hitter = server        # whoever hit it last (or is about to serve)
        self.players[server].target = (0.6 * self.court * server, -2.6 * server)
        self.players[-server].target = (-1.1 * self.court * server, 3.8 * server)
        x, y = self.players[server].target
        self.players[server].contact = (STAND_OFF, STAND_OFF, SERVE_HEIGHT)
        self.shuttle = (x + STAND_OFF * server, y + STAND_OFF * server, SERVE_HEIGHT)
        self.path = [Moment(0, self.shuttle, 0)]

    def update(self, dt, pressed, aim=0):
        self.change_settings(pressed)
        self.change_power(pressed)
        if self.slow:
            dt *= SLOW
        self.now += dt
        if self.dust:
            self.dust.update(dt)
        if self.state == "over" and "n" in pressed:
            self.new_game()
        elif self.state == "point" and self.now > PAUSE:
            self.start_rally()
        elif self.state == "serve":
            self.update_serve(pressed, aim)
        elif self.state == "rally":
            self.update_rally(pressed, aim)
        for player in self.players.values():
            player.update(dt)

    def update_serve(self, pressed, aim):
        server = self.score.server
        if self.swing:
            if self.now >= self.swing.time:
                self.strike(server, self.shuttle)
        elif not any(player.running for player in self.players.values()):
            shot = None
            if server == -1 and self.now > PAUSE:
                shot, aim = brain.choose_serve(), 0
            elif server == 1:
                for key in pressed:
                    if key in SHOTS:
                        shot = self.powered(HIGH_SERVE if key in "14" else LOW_SERVE)
            if shot:
                middle_of_box = -1.3 * self.court * server
                self.start_swing(server, shot, middle_of_box + 0.8 * aim, 0)

    def update_rally(self, pressed, aim):
        receiver = -self.hitter
        if self.swing and self.now >= self.swing.time:
            reached = [m for m in self.path if m.time <= self.now]
            self.strike(receiver, reached[-1].position)
        elif self.now >= self.path[-1].time:
            self.land()
        elif self.meeting and not self.swing:
            if receiver == 1:
                for key in pressed:
                    if key in SHOTS and self.players[1].swing_age is None:
                        self.your_swing(self.powered(SHOTS[key]), aim * AIM_WIDTH)
                        break
            elif self.reply and self.now >= self.reply.time - SWING_TIME / 2:
                self.start_swing(-1, *self.reply[1:])
                self.reply = None

    def your_swing(self, shot, target_x):
        late = self.now + SWING_TIME / 2 - self.meeting.time
        self.message = f"{shot.name}: {abs(late):.2f} s {'late' if late > 0 else 'early'}"
        if abs(late) <= GOOD_TIMING:
            self.start_swing(1, shot, target_x, late)
        else:
            self.message += " - missed it!"
            self.players[1].swing()

    def start_swing(self, facing, shot, target_x, late):
        self.players[facing].swing()
        self.swing = Swing(self.now + SWING_TIME / 2, shot, target_x, late)

    def strike(self, facing, shuttle):
        """The racket meets the shuttle: send it off, and get the other player running."""
        self.serving = self.state == "serve"
        self.path = hit(self.swing.shot, shuttle, facing, self.swing.target_x,
                        self.swing.late, self.air)
        if facing == -1:
            self.message = f"opponent: {self.swing.shot.name}"
        self.state, self.now, self.swing, self.hitter = "rally", 0, None, facing
        self.players[facing].target = self.players[facing].home
        receiver, landing = self.players[-facing], self.path[-1].position
        self.meeting = self.reply = None
        if landing[1] * facing > 0:          # it got over the net
            self.meeting = receiver.plan(self.path)
        if self.meeting and facing == 1:
            self.think(landing)

    def think(self, landing):
        """The opponent decides how to reply as soon as you have hit it."""
        x, y, _ = landing
        nearly = (x * (1 - OUT_BY / 3), y - OUT_BY)
        if not (self.landed_in(landing) or self.landed_in(nearly)):
            self.meeting = None              # clearly going out: leave it
            return
        shot, target_x = brain.choose_shot(self.meeting.position, self.players[1], self.level, self.air)
        late = brain.timing(self.level)
        if abs(late) <= GOOD_TIMING:
            self.reply = Swing(self.meeting.time + late, shot, target_x, late)

    def landed_in(self, landing):
        if self.serving:
            return serve_is_in(landing, self.hitter, self.court)
        return is_in(landing, self.hitter)

    def land(self):
        """The shuttle is on the floor: who won the rally?"""
        landing = self.path[-1].position
        good = self.landed_in(landing)
        if good:
            why = "in!"
            if self.effects:
                self.dust = Dust(self.path)
        elif landing[1] * self.hitter <= 0:
            why = "into the net" if abs(landing[1]) < 1 else "short"
        else:
            why = "out"
        winner = self.hitter if good else -self.hitter
        self.score.point_to(winner)
        self.message = f"{why}  -  point to {'you' if winner == 1 else 'the opponent'}"
        self.state, self.now = "point", 0
        if self.score.winner():
            self.state = "over"
            self.message = "YOU WIN!" if self.score.winner() == 1 else "The opponent wins."
            self.message += "   Press n for a new game"

    def draw(self, canvas, camera):
        if self.dust and self.dust.is_far(camera):
            self.dust.draw(canvas, camera)
        draw_scene(canvas, camera, self.players[1], self.players[-1])
        if self.state == "rally":
            draw_flight(canvas, camera, self.path, YELLOW, self.now)
            if self.hitter == -1 and self.meeting:   # show where you will hit it
                x, y, z = self.meeting.position
                for side in (-0.2, 0.2):
                    camera.line(canvas, (x + side, y, z), (x, y, z + 0.2), BLUE)
                    camera.line(canvas, (x + side, y, z), (x, y, z - 0.2), BLUE)
        else:
            draw_flight(canvas, camera, self.path[-1:], YELLOW, None)
        if self.dust and not self.dust.is_far(camera):
            self.dust.draw(canvas, camera)
        message = self.message
        if self.state == "serve" and self.score.server == 1 and not self.swing:
            message = "Your serve: 1 high, 2 low"
        canvas.text(1, 0, message, WHITE)
        server = self.score.server
        points = self.score.points
        canvas.text(1, 1, f"{'*' if server == 1 else ' '}you {points[1]} : {points[-1]} opponent{'*' if server == -1 else ' '}", GREY)
        if self.state == "rally":
            flying = [m for m in self.path if m.time <= self.now][-1]
            canvas.text(1, 2, f"hit at {self.path[0].speed * 3.6:.0f} km/h   now {flying.speed * 3.6:.0f} km/h"
                              f"   height {flying.position[2]:.1f} m", YELLOW)
        settings = self.level.name + ("  SLOW MOTION" if self.slow else "") + ("" if self.air else "  NO AIR") + ("  DUST" if self.effects else "")
        canvas.text(canvas.columns - len(settings) - 1, 0, settings, WHITE)
        power = f"power: {POWERS[self.power]}"
        canvas.text(canvas.columns - len(power) - 1, 1, power, BLUE if self.power else GREY)
        canvas.text(1, canvas.rows - 2, "s slow motion   a air on/off   d difficulty   e dust on/off   g graphics   n new game (when over)", GREY)
        canvas.text(1, canvas.rows - 1, "1 clear  2 drop  3 smash  4 lift   hold h/l aim   j/k power   arrows +/- p c view   q quit", GREY)


if __name__ == "__main__":
    run(lambda: play(Match()), hold_keys=True)
