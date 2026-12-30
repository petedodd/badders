"""A real badminton court, in metres, measured from the middle of the net."""
SIDE_LINE, SINGLES_SIDE_LINE = 3.05, 2.59
BACK_LINE, DOUBLES_SERVICE_LINE, SERVICE_LINE = 6.7, 5.94, 1.98
NET_HEIGHT, POST_HEIGHT, NET_DEPTH = 1.524, 1.55, 0.76   # the net sags in the middle

GREEN, WHITE, GREY = (70, 150, 110), (230, 230, 235), (95, 100, 110)


def floor_lines():
    """Every painted line, as a pair of (x, y) ends."""
    lines = []
    for x in (-SIDE_LINE, -SINGLES_SIDE_LINE, SINGLES_SIDE_LINE, SIDE_LINE):
        lines.append(((x, -BACK_LINE), (x, BACK_LINE)))
    for y in (SERVICE_LINE, DOUBLES_SERVICE_LINE, BACK_LINE):
        lines.append(((-SIDE_LINE, y), (SIDE_LINE, y)))
        lines.append(((-SIDE_LINE, -y), (SIDE_LINE, -y)))
    lines.append(((0, SERVICE_LINE), (0, BACK_LINE)))      # the centre lines stop
    lines.append(((0, -SERVICE_LINE), (0, -BACK_LINE)))    # at the service lines
    return lines


def draw_court(canvas, camera):
    for (x1, y1), (x2, y2) in floor_lines():
        camera.line(canvas, (x1, y1, 0), (x2, y2, 0), GREEN)
    # The net: upright strings first, then the edges on top
    for i in range(1, 12):
        x = -SIDE_LINE + i * 2 * SIDE_LINE / 12
        camera.line(canvas, (x, 0, NET_HEIGHT - NET_DEPTH), (x, 0, NET_HEIGHT), GREY)
    for side in (-SIDE_LINE, SIDE_LINE):
        camera.line(canvas, (side, 0, 0), (side, 0, POST_HEIGHT), WHITE)
        camera.line(canvas, (side, 0, POST_HEIGHT), (0, 0, NET_HEIGHT), WHITE)
        camera.line(canvas, (side, 0, POST_HEIGHT - NET_DEPTH), (0, 0, NET_HEIGHT - NET_DEPTH), GREY)
