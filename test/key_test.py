env = None
pg = None


def init(environ):
    global env, pg
    env = environ
    pg = env['pg']
    tests = [test_key_name,
             test_key_get_pressed,
             test_key_mods_repeat]
    return tests


def test_key_name():
    assert pg.key.name(pg.K_a) == 'a'
    assert pg.key.name(pg.K_ESCAPE) == 'escape'


def test_key_get_pressed():
    keys = pg.key.get_pressed()
    assert len(keys) == 512
    assert keys[pg.K_a] in (True, False)


def test_key_mods_repeat():
    assert isinstance(pg.key.get_mods(), int)
    pg.key.set_repeat(400, 30)
    repeat = pg.key.get_repeat()
    assert repeat[0] == 400 and repeat[1] == 30
    pg.key.set_repeat()
    repeat = pg.key.get_repeat()
    assert repeat[0] == 0 and repeat[1] == 0
