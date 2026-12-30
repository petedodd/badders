"""The rules of singles: what's in, who scores, who serves from where."""
from badders.court import BACK_LINE, SERVICE_LINE, SINGLES_SIDE_LINE

WIN, MOST = 21, 30   # first to 21, two points clear, but 30 always wins


def is_in(landing, facing):
    """Did a rally shot land in? `facing` is 1 if you hit it, -1 if the opponent did."""
    x, y = landing[0], landing[1] * facing
    return abs(x) <= SINGLES_SIDE_LINE and 0 < y <= BACK_LINE


def serve_is_in(landing, facing, court):
    """A serve must cross to the diagonal box. `court` is 1 for the server's right, -1 left."""
    x, y = landing[0] * facing, landing[1] * facing
    return 0 <= -x * court <= SINGLES_SIDE_LINE and SERVICE_LINE <= y <= BACK_LINE


class Score:
    """Points are kept by facing: points[1] is you, points[-1] is the opponent."""

    def __init__(self):
        self.points = {1: 0, -1: 0}
        self.server = 1

    def point_to(self, facing):
        self.points[facing] += 1
        self.server = facing   # whoever wins the rally serves next

    def service_court(self):
        """Serve from the right (1) when your score is even, the left (-1) when it's odd."""
        return 1 if self.points[self.server] % 2 == 0 else -1

    def winner(self):
        """Return 1, -1, or None if the game isn't over."""
        for facing in (1, -1):
            mine, theirs = self.points[facing], self.points[-facing]
            if mine == MOST or (mine >= WIN and mine - theirs >= 2):
                return facing
        return None
