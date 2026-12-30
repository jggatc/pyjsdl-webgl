env = None
pg = None


def init(environ):
    global env, pg
    env = environ
    pg = env['pg']
    tests = [test_event_get,
             test_event_poll,
             test_event_wait,
             test_event_peek,
             test_event_clear,
             test_event_block,
             test_event_post,
             test_event_attrs,
             test_event_name]
    return tests


def test_event_get():
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    assert pg.event.get() == []    # __:opov
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get()
    assert [e.type for e in evts] == events    # __:opov
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get(events[0])
    assert [e.type for e in evts] == events[:1]    # __:opov
    evts = pg.event.get()
    assert [e.type for e in evts] == events[1:]    # __:opov
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get([events[1],events[2]])
    assert [e.type for e in evts] == events[1:]    # __:opov
    evts = pg.event.get()
    assert [e.type for e in evts] == events[:1]    # __:opov


def test_event_poll():
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    assert pg.event.poll().type == pg.NOEVENT
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = [pg.event.poll() for i in range(len(events))]
    assert [e.type for e in evts] == events    # __:opov


def test_event_wait():
    #event.wait() is not implemented on the js path, so only run on pygame
    if env['library'] != 'pygame':
        raise NotImplementedError()
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = []
    while len(evts) < len(events):
        e = pg.event.wait()
        if e.type in events:
            evts.append(e)
    assert [e.type for e in evts] == events    # __:opov
    #spurious events (e.g. window events under a real video driver) may remain
    assert [e.type for e in pg.event.get() if e.type in events] == []    # __:opov
    if env['platform'] != 'js':    #waiting not implemented
        pg.time.set_timer(events[0], 30)
        try:
            evt = None
            while evt is None or evt.type != events[0]:
                #poll without pumping: event.wait() pumps the video driver,
                #which can spin under a real (e.g. Wayland) driver
                evts = pg.event.get(pump=False)
                for e in evts:
                    if e.type == events[0]:
                        evt = e
                pg.time.wait(5)
            assert evt.type == events[0]
        finally:
            pg.time.set_timer(events[0], 0)


def test_event_peek():
    #peek() pumps the video driver and can hang under a real (e.g. Wayland) driver
    if env['library'] == 'pygame':
        raise NotImplementedError()
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    for evt in events:
        assert pg.event.peek(evt) == False
        pg.event.post(event_obj[evt])
        assert pg.event.peek(evt) == True


def test_event_clear():
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    for evt in events:
        pg.event.post(event_obj[evt])
    pg.event.clear()
    assert pg.event.get() == []    # __:opov
    for evt in events:
        pg.event.post(event_obj[evt])
    pg.event.clear(events[0])
    evts = pg.event.get()
    assert [e.type for e in evts] == events[1:]    # __:opov
    for evt in events:
        pg.event.post(event_obj[evt])
    pg.event.clear((events[0], events[1]))
    evts = pg.event.get()
    assert [e.type for e in evts] == events[2:]    # __:opov


def test_event_block():
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.MOUSEMOTION]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    for evt in events:
        pg.event.post(event_obj[evt])
    pg.event.set_blocked(events[2])
    pg.event.clear()
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get()
    assert [e.type for e in evts] == events[:2]    # __:opov
    pg.event.set_allowed(None)
    pg.event.clear()
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get()
    assert [e.type for e in evts] == events    # __:opov


def test_event_post():
    events = [pg.KEYDOWN, pg.MOUSEBUTTONDOWN, pg.USEREVENT]
    event_obj = {}
    for evt in events:
        event_obj[evt] = pg.event.Event(evt)
    pg.event.clear()
    for evt in events:
        pg.event.post(event_obj[evt])
    evts = pg.event.get()
    assert [e.type for e in evts if e.type in events] == events    # __:opov
    evt_obj = pg.event.Event(pg.USEREVENT,{'x':1,'y':2,'z':3})
    pg.event.post(evt_obj)
    evts = pg.event.get()
    e = [ev for ev in evts if ev.type==pg.USEREVENT][0]
    assert (e.type==pg.USEREVENT and e.x==1 and e.y==2 and e.z==3)


def test_event_attrs():
    e = pg.event.Event(pg.USEREVENT, x=1, y=2)
    assert e.x == 1 and e.y == 2
    e = pg.event.Event(pg.USEREVENT, {'x':1, 'y':2})
    assert e.x == 1 and e.y == 2
    #missing attribute raises AttributeError
    try:
        e.nonexistent
        assert False
    except AttributeError:
        pass


def test_event_name():
    assert pg.event.event_name(pg.QUIT) == 'Quit'
    pg.event.set_blocked(pg.KEYDOWN)
    assert pg.event.get_blocked(pg.KEYDOWN) == True
    pg.event.set_allowed(pg.KEYDOWN)
    assert pg.event.get_blocked(pg.KEYDOWN) == False

