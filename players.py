"""Stick-figure players who run to the shuttle and swing."""
import math

TOP_SPEED = 6                 # running speed, metres per second
SWING_TIME = 0.2              # a whole swing; the racket meets the shuttle halfway through
LOWEST, HIGHEST = 0.3, 2.5    # heights a player can hit from
QUICKEST = 0.5                # seconds we allow for you to react and swing
STAND_OFF = 0.35              # stand this far behind, and to the left of, the shuttle
READY = (0.45, 0.4, 1.2)      # where the racket head waits (right, forward, up)
OVERHEAD = (0.35, 0.35, 2.4)


class Player:
    def __init__(self, x, y, facing, colour, speed=TOP_SPEED):
        self.x, self.y = self.target = self.home = (x, y)
        self.facing = facing      # 1 looks towards +y (you), -1 towards -y (opponent)
        self.colour = colour
        self.speed = speed
        self.ran = 0              # metres run so far, which moves the legs
        self.running = False
        self.swing_age = None     # seconds since the swing began, or None
        self.contact = OVERHEAD   # where the racket meets the shuttle

    def place(self, right, forward, up):
        """Turn body directions into a point on court."""
        return self.x + right * self.facing, self.y + forward * self.facing, up

    def stand_for(self, shuttle):
        """Where to stand to hit a shuttle at this point."""
        x, y, z = shuttle
        return x - STAND_OFF * self.facing, y - STAND_OFF * self.facing

    def plan(self, path):
        """Find the first moment we could hit the shuttle, and start running there.

        Returns that Moment, or None if we can't get there in time.
        """
        self.target = self.stand_for(path[-1].position)   # can't reach it? run anyway
        for moment in path[::10]:
            x, y, z = moment.position
            our_side = y * self.facing < -0.3
            if our_side and LOWEST <= z <= HIGHEST and moment.time >= QUICKEST:
                spot = self.stand_for(moment.position)
                if math.dist((self.x, self.y), spot) <= self.speed * moment.time:
                    self.target = spot
                    self.contact = (STAND_OFF, STAND_OFF, z)
                    return moment
        return None

    def swing(self):
        if self.swing_age is None:
            self.swing_age = 0

    def update(self, dt):
        """Run towards the target and carry on with any swing."""
        gap = math.dist((self.x, self.y), self.target)
        stride = min(gap, self.speed * dt)
        self.running = gap > 0.01
        if self.running:
            self.x += (self.target[0] - self.x) * stride / gap
            self.y += (self.target[1] - self.y) * stride / gap
            self.ran += stride
        if self.swing_age is not None:
            self.swing_age += dt
            if self.swing_age > SWING_TIME:
                self.swing_age = None

    def racket_head(self):
        """The middle of the racket head, as (right, forward, up)."""
        if self.swing_age is None:
            return READY
        right, forward, up = self.contact
        # Swing round the shoulder, from behind us to in front of us
        shoulder = 1.4
        reach = math.hypot(forward, up - shoulder)
        middle = math.atan2(up - shoulder, forward)
        turn = math.radians(200) * (self.swing_age / SWING_TIME - 0.5)
        angle = middle - turn if up > shoulder else middle + turn   # over the top, or under
        return right, reach * math.cos(angle), shoulder + reach * math.sin(angle)

    def draw(self, canvas, camera):
        def limb(a, b):
            camera.line(canvas, self.place(*a), self.place(*b), self.colour)

        def ring(right, forward, up, size):
            points = [(right + size * math.cos(math.radians(d)), forward, up + size * math.sin(math.radians(d)))
                      for d in range(0, 361, 45)]
            for a, b in zip(points, points[1:]):
                limb(a, b)

        hips, neck, shoulder = (0, 0, 0.85), (0, 0, 1.45), (0.1, 0, 1.4)
        step = 0.4 * math.sin(self.ran * 4) if self.running else 0
        limb((-0.22, step, 0), hips)
        limb((0.22, -step, 0), hips)
        limb(hips, neck)
        limb(neck, (-0.35, 0.2, 1.1))      # spare arm
        ring(0, 0, 1.62, 0.15)             # head

        head = self.racket_head()
        hand = tuple(s + (h - s) * 0.5 for s, h in zip(shoulder, head))
        limb(shoulder, hand)
        limb(hand, head)
        ring(*head, 0.13)
