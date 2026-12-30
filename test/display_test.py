env = None
pg = None
width = None
height = None


def init(environ):
    global env, pg, width, height
    env = environ
    pg = env['pg']
    width = env['width']
    height = env['height']
    tests = [test_display_init,
             test_display_surface,
             test_display_caption,
             test_display_flip_update]
    return tests


def test_display_init():
    assert pg.display.get_init() == True
    assert pg.display.get_active() == True


def test_display_surface():
    surf = pg.display.get_surface()
    assert surf.get_size() == (width, height)    # __:opov
    assert surf.get_width() == width
    assert surf.get_height() == height


def test_display_caption():
    pg.display.set_caption('test')
    if env['library'] == 'pygame':
        #pygame returns (title, icontitle) tuple
        assert pg.display.get_caption()[0] == 'test'
    else:
        assert pg.display.get_caption() == 'test'


def test_display_flip_update():
    pg.display.flip()
    pg.display.update()
    pg.display.update((0,0,10,10))
