env = None
pg = None


def init(environ):
    global env, pg
    env = environ
    pg = env['pg']
    tests = [test_mouse_get_pressed,
             test_mouse_get_focused,
             test_mouse_get_visible]
    return tests


def test_mouse_get_pressed():
    pressed = pg.mouse.get_pressed()
    assert len(pressed) == 3
    for p in pressed:
        assert p in (True, False)


def test_mouse_get_focused():
    assert pg.mouse.get_focused() in (True, False)


def test_mouse_get_visible():
    if env['library'] != 'pygame':
        raise NotImplementedError()
    assert pg.mouse.get_visible() in (True, False)
