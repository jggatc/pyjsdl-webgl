# Tests for the pyjsdl-webgl GPU display path.
# WebGL-only behavior (no cross-frame persistence, GPU readback via
# snapshot/get_at, dirty texture re-upload, GL transforms, Pixi filters).
# Shared with pyjsdl-ts and pygame: those libraries raise NotImplementedError
# and are reported skipped.
env = None
pg = None
display = None
persist_frame = 0


def init(environ):
    global env, pg, display
    env = environ
    pg = env['pg']
    display = env['display']
    tests = [test_gl_display_blit,
             test_gl_display_fill,
             test_gl_display_get_at,
             test_gl_display_snapshot,
             test_gl_display_persist,
             test_gl_surface_dirty,
             test_gl_transform,
             test_gl_transform_blit,
             test_gl_filter_attributes,
             test_gl_filter_presets,
             test_gl_filter_display]
    return tests


def _webgl_only():
    if env['library'] != 'pyjsdl-webgl':
        raise NotImplementedError()


def test_gl_display_blit():
    #blit to the display composites on GPU; snapshot reads it back like CPU blit
    _webgl_only()
    s = pg.Surface((10,10))
    s.fill((255,0,0))
    display.blit(s, (0,0))
    c = pg.display.snapshot().get_at((5,5))
    assert (c.r,c.g,c.b) == (255,0,0)    # __:opov
    c = pg.display.snapshot().get_at((15,15))
    #undrawn area is transparent
    assert (c.r,c.g,c.b) == (0,0,0) and c.a == 0    # __:opov


def test_gl_display_fill():
    _webgl_only()
    display.fill((0,255,0))
    c = pg.display.snapshot().get_at((5,5))
    assert (c.r,c.g,c.b) == (0,255,0)    # __:opov


def test_gl_display_get_at():
    #display.get_at/set_at read/write pixels through the stage (set_at is per-frame)
    _webgl_only()
    display.set_at((0,0), (255,255,0))
    c = display.get_at((0,0))
    assert (c.r,c.g,c.b) == (255,255,0)    # __:opov


def test_gl_display_snapshot():
    #snapshot captures a sub-region and toDataURL serializes the composited display
    _webgl_only()
    s = pg.Surface((20,20))
    s.fill((0,0,0))
    display.blit(s, (0,0))
    s2 = pg.Surface((10,10))
    s2.fill((255,255,0))
    display.blit(s2, (5,5))
    snap = pg.display.snapshot((5,5,10,10))
    assert snap.get_size() == (10,10)    # __:opov
    c = snap.get_at((0,0))
    assert (c.r,c.g,c.b) == (255,255,0)    # __:opov
    data = pg.display.get_surface().toDataURL()
    # __pragma__ ('opov')
    assert data[:22] == 'data:image/png;base64,'
    # __pragma__ ('noopov')


def test_gl_display_persist():
    #the stage is cleared each frame: a blit shows this frame, not the next
    global persist_frame
    _webgl_only()
    if persist_frame == 0:
        s = pg.Surface((10,10))
        s.fill((255,0,0))
        display.blit(s, (0,0))
        c = pg.display.snapshot().get_at((5,5))
        assert (c.r,c.g,c.b) == (255,0,0)    # __:opov
        persist_frame = 1
        return True
    c = pg.display.snapshot().get_at((5,5))
    assert (c.r,c.g,c.b) == (0,0,0) and c.a == 0    # __:opov
    persist_frame = 0


def test_gl_surface_dirty():
    #changing a source surface after a blit re-uploads it (dirty) on the next blit
    _webgl_only()
    s = pg.Surface((10,10))
    s.fill((255,0,0))
    display.blit(s, (0,0))
    s.fill((0,255,0))
    display.blit(s, (0,0))
    c = pg.display.snapshot().get_at((5,5))
    assert (c.r,c.g,c.b) == (0,255,0)    # __:opov


def test_gl_transform():
    #set_use_gl makes transform.rotate return a GLTransform descriptor
    _webgl_only()
    s = pg.Surface((10,20))
    s.fill((255,0,0))
    pg.transform.set_use_gl(True)
    assert pg.transform.get_use_gl() == True
    t = pg.transform.rotate(s, 90)
    assert t._is_gl_transform == True
    #90 degrees swaps the bounding box dimensions
    assert (t.disp_w,t.disp_h) == (20,10)    # __:opov
    t2 = pg.transform.rotate(s, 90, use_gl=False)
    assert hasattr(t2, '_is_gl_transform') == False
    pg.transform.set_use_gl(False)
    assert pg.transform.get_use_gl() == False


def test_gl_transform_blit():
    #a GLTransform descriptor blits as a rotated GPU sprite
    _webgl_only()
    pg.transform.set_use_gl(True)
    s = pg.Surface((20,20))
    s.fill((0,0,0))
    s.fill((255,0,0), (0,0,10,20))
    t = pg.transform.rotate(s, 90)
    display.blit(t, (0,0))
    c = pg.display.snapshot().get_at((10,15))
    #the left red column rotates to the top
    assert (c.r,c.g,c.b) == (255,0,0)    # __:opov
    c = pg.display.snapshot().get_at((10,5))
    assert (c.r,c.g,c.b) == (0,0,0)    # __:opov
    pg.transform.set_use_gl(False)


def test_gl_filter_attributes():
    _webgl_only()
    f = pg.filters.blur(8)
    assert f.strength == 8 and f.quality == 4
    f = pg.filters.alpha(0.5)
    assert f.alpha == 0.5
    f = pg.filters.noise(1, 0.4)
    assert f.seed == 1 and f.noise == 0.4


def test_gl_filter_presets():
    #ColorMatrixFilter presets construct and grayscale equalizes the color rows
    _webgl_only()
    assert pg.filters.color_matrix() is not None
    assert pg.filters.grayscale() is not None
    assert pg.filters.black_and_white() is not None
    assert pg.filters.sepia() is not None
    assert pg.filters.invert() is not None
    assert pg.filters.brightness() is not None
    assert pg.filters.contrast() is not None
    assert pg.filters.saturate() is not None
    assert pg.filters.hue() is not None
    f = pg.filters.grayscale()
    m0 = f.matrix[0]
    #grayscale equalizes the R/G/B rows (compare rounded: matrix entries are floats)
    assert int(m0*1000) == int(f.matrix[5]*1000) and int(m0*1000) == int(f.matrix[10]*1000)


def test_gl_filter_display():
    #display filters change the composited output; clear_filters restores it
    _webgl_only()
    s = pg.Surface((20,20))
    s.fill((255,255,255))
    display.blit(s, (0,0))
    pg.display.set_filter(pg.filters.blur(4))
    blurred = pg.display.snapshot().get_at((2,2)).r
    pg.display.clear_filters()
    cleared = pg.display.snapshot().get_at((2,2)).r
    assert blurred < cleared
    assert cleared == 255
    #set_filter() with no arguments also clears
    pg.display.set_filter(pg.filters.noise(99, 0.3))
    pg.display.set_filter()
    assert pg.display.snapshot().get_at((2,2)).r == 255
