"""Does the camera see things the way your eyes do?

Run with:  python3 -m tests.test_camera
"""
from badders.camera import TARGET, Camera
from badders.canvas import Canvas
from badders.court import BACK_LINE, SIDE_LINE
from badders.views import VIEWS

canvas = Canvas(120, 38)
MIDDLE = (canvas.width / 2, canvas.height / 2)


def close(ours, exact, within=0.001):
    assert abs(ours - exact) <= within, f"got {ours:.4f}, expected {exact:.4f}"


def test_target_is_always_in_the_middle():
    for turn in range(0, 360, 45):
        x, y = Camera(turn, 30, 20).to_screen(TARGET, canvas)
        close(x, MIDDLE[0])
        close(y, MIDDLE[1])


def test_twice_as_far_looks_half_the_size():
    post = (1, 0, TARGET[2])
    near = Camera(0, 0, 10).to_screen(post, canvas)[0] - MIDDLE[0]
    far = Camera(0, 0, 20).to_screen(post, canvas)[0] - MIDDLE[0]
    close(near, far * 2)


def test_left_and_right_swap_from_the_other_end():
    assert Camera(turn=0).to_screen((2, 0, 1), canvas)[0] > MIDDLE[0]
    assert Camera(turn=180).to_screen((2, 0, 1), canvas)[0] < MIDDLE[0]


def test_higher_things_are_higher_on_screen():
    # Rows count DOWN from the top of the screen, so higher means a smaller number
    camera = Camera()
    assert camera.to_screen((0, 0, 3), canvas)[1] < camera.to_screen((0, 0, 0), canvas)[1]


def test_things_behind_the_camera_are_not_drawn():
    assert Camera(0, 0, 13).to_screen((0, -20, 1), canvas) is None


def test_lines_that_pass_the_camera_are_trimmed_not_lost():
    paper = Canvas(120, 38)
    Camera(0, 9, 4).line(paper, (1, -6.7, 0), (1, 6.7, 0), (255, 255, 255))
    assert paper.dots


def test_whole_court_fits_in_both_views():
    for view in VIEWS.values():
        for x in (-SIDE_LINE, SIDE_LINE):
            for y in (-BACK_LINE, BACK_LINE):
                across, down = Camera(*view).to_screen((x, y, 0), canvas)
                assert 0 <= across < canvas.width and 0 <= down < canvas.height - 4, (view, x, y)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok  ", name[5:].replace("_", " "))
