env = None
pg = None


def init(environ):
    global env, pg
    env = environ
    pg = env['pg']
    tests = [test_font_init,
             test_font_size,
             test_font_render,
             test_font_style]
    return tests


def test_font_init():
    pg.font.init()
    assert pg.font.get_init() == True
    assert pg.font.get_default_font() != ''
    assert len(pg.font.get_fonts()) > 0


def test_font_size():
    font = pg.font.SysFont('arial', 16)
    w, h = font.size('Test')
    assert w > 0 and h > 0
    assert font.get_linesize() > 0


def test_font_render():
    font = pg.font.SysFont('arial', 16)
    surf = font.render('W', True, (255,0,0))
    w, h = font.size('W')
    assert surf.get_size() == (w, h)    # __:opov
    found = False
    for x in range(w):
        if surf.get_at((x, h//2)).r > 0:
            found = True
            break
    assert found


def test_font_style():
    font = pg.font.SysFont('arial', 16)
    font.set_bold(True)
    assert font.get_bold() == True
    font.set_bold(False)
    assert font.get_bold() == False
    font.set_italic(True)
    assert font.get_italic() == True
    font.set_italic(False)
    assert font.get_italic() == False
    font.set_underline(True)
    assert font.get_underline() == True
    font.set_underline(False)
    assert font.get_underline() == False
