canvas = None

event = None


def set_env(key, val):
    global canvas, event
    if key == 'canvas':
        canvas = val
    elif key == 'event':
        event = val

