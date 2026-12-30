"""
**Transform module**

The module provides surface transformation functionality.
"""

from math import pi as _pi, sin as _sin, cos as _cos, ceil as _ceil
from pyjsdl.pyjsobj import fabs as _fabs
from pyjsdl.pylib import int
from pyjsdl.surface import Surface
from pyjsdl import constants as Const


_deg_rad = _pi/180.0


_use_gl = False


def set_use_gl(flag):
    """
    Enable (flag truthy) or disable GPU-native transforms for this module.

    When enabled, transform functions return a GLTransform descriptor
    applied on the GPU at blit time instead of a rasterized Surface.
    pyjsdl/browser only. A per-call use_gl keyword (None follows the
    global, True forces the GPU path, False the CPU path) overrides
    this global for that call.
    """
    global _use_gl
    _use_gl = bool(flag)


def get_use_gl():
    """
    Return whether GPU-native transforms are enabled module-wide.
    """
    return _use_gl


class GLTransform:
    """
    Descriptor returned by transform fns when GL mode is active.

    Not a Surface: it carries the source surface plus the GPU rotation/scale
    to apply at blit time. Only consumable by the display surface's blit
    (StageSurface.blit); it cannot be blitted to a source surface or queried
    like a Surface.

    disp_w/disp_h are the transformed sprite's bounding-box size, used
    so the blit position is the top-left of that box (matching pygame's
    transform+blit semantics: blit(transform.rotate(s,a), (x,y)) places the
    bounding box's top-left at (x,y)).
    """

    _is_gl_transform = True

    def __init__(self, source, rotation, scale_x, scale_y, disp_w, disp_h):
        self.source = source
        self.rotation = rotation
        self.scale_x = scale_x
        self.scale_y = scale_y
        self.disp_w = disp_w
        self.disp_h = disp_h
        self.alpha = source._alpha


def _gl_rotate(source, angle):
    """Build a GLTransform for a pure rotation (matches CPU bbox + CCW sense)."""
    theta = angle * _deg_rad
    cos_theta = _fabs(_cos(theta))
    sin_theta = _fabs(_sin(theta))
    w, h = source.width, source.height
    disp_w = int((w * cos_theta) + (h * sin_theta))
    disp_h = int((w * sin_theta) + (h * cos_theta))
    return GLTransform(source, -theta, 1, 1, disp_w, disp_h)


# __pragma__ ('kwargs')

def rotate(surface, angle, use_gl=None):
    """
    Return Surface rotated by the given angle.

    use_gl (keyword) selects the transform path for this call: None
    (default) follows the module global (set_use_gl), True returns a
    GLTransform descriptor applied on the GPU at blit time, False forces
    the pygame-compatible CPU (rasterized Surface) path.
    """
    if use_gl is None:
        use_gl = _use_gl
    if use_gl:
        return _gl_rotate(surface, angle if angle else 0)
    if not angle:
        return surface.copy()
    theta = angle * _deg_rad
    width_i = surface.width
    height_i = surface.height
    cos_theta = _fabs(_cos(theta))
    sin_theta = _fabs(_sin(theta))
    width_f = int((width_i * cos_theta) + (height_i * sin_theta))
    height_f = int((width_i * sin_theta) + (height_i * cos_theta))
    surf = Surface((width_f, height_f), Const.SRCALPHA)
    surf.saveContext()
    surf.translate(width_f/2.0, height_f/2.0)
    surf.rotate(-theta)
    surf.drawImage(surface.canvas, -width_i/2, -height_i/2)
    surf.restoreContext()
    surf._colorkey = surface._colorkey
    surf._alpha = surface._alpha
    return surf


def rotozoom(surface, angle, size, use_gl=None):
    """
    Return Surface rotated and resized by the given angle and size.

    use_gl (keyword) selects the transform path for this call: None
    (default) follows the module global (set_use_gl), True returns a
    GLTransform descriptor (GPU rotation + scale at blit time), False
    forces the pygame-compatible CPU (rasterized Surface) path.
    """
    if use_gl is None:
        use_gl = _use_gl
    if use_gl:
        theta = angle * _deg_rad
        w_i = int(surface.width * size)
        h_i = int(surface.height * size)
        cos_theta = _fabs(_cos(theta))
        sin_theta = _fabs(_sin(theta))
        disp_w = int(_ceil((w_i * cos_theta) + (h_i * sin_theta)))
        if disp_w % 2:
            disp_w += 1
        disp_h = int(_ceil((w_i * sin_theta) + (h_i * cos_theta)))
        if disp_h % 2:
            disp_h += 1
        return GLTransform(surface, -theta, size, size, disp_w, disp_h)
    if not angle:
        width = int(surface.width * size)
        height = int(surface.height * size)
        return scale(surface, (width, height))
    theta = angle * _deg_rad
    width_i = int(surface.width * size)
    height_i = int(surface.height * size)
    cos_theta = _fabs(_cos(theta))
    sin_theta = _fabs(_sin(theta))
    width_f = int(_ceil((width_i * cos_theta) + (height_i * sin_theta)))
    if width_f % 2:
        width_f += 1
    height_f = int(_ceil((width_i * sin_theta) + (height_i * cos_theta)))
    if height_f % 2:
        height_f += 1
    surf = Surface((width_f, height_f), Const.SRCALPHA)
    surf.saveContext()
    surf.translate(width_f/2.0, height_f/2.0)
    surf.rotate(-theta)
    surf.drawImage(surface.canvas,
                   0, 0, surface.width, surface.height,
                   -width_i/2, -height_i/2, width_i, height_i)
    surf.restoreContext()
    surf._colorkey = surface._colorkey
    surf._alpha = surface._alpha
    return surf


def scale(surface, size, dest=None, use_gl=None):
    """
    Return Surface resized by the given size.

    An optional destination surface can be provided (ignored when use_gl is
    true, since a GPU transform cannot be written into a 2D dest surface).

    use_gl (keyword) selects the transform path for this call: None
    (default) follows the module global (set_use_gl), True returns a
    GLTransform descriptor (GPU scale at blit time), False forces the
    pygame-compatible CPU (rasterized Surface) path.
    """
    if use_gl is None:
        use_gl = _use_gl
    if use_gl:
        w, h = surface.width, surface.height
        return GLTransform(surface, 0, size[0] / w, size[1] / h,
                           size[0], size[1])
    if not dest:
        surf = Surface(size, Const.SRCALPHA)
    else:
        surf = dest
    surf.drawImage(surface.canvas,
                   0, 0, surface.width, surface.height,
                   0, 0, size[0], size[1])
    surf._colorkey = surface._colorkey
    surf._alpha = surface._alpha
    return surf


def smoothscale(surface, size, use_gl=None):
    """
    Return Surface resized by the given size.

    Calls scale(). use_gl (keyword) is forwarded: None (default) follows
    the module global (set_use_gl), True returns a GLTransform
    descriptor, False forces the pygame-compatible CPU path.
    """
    return scale(surface, size, None, use_gl)


def scale2x(surface, dest=None, use_gl=None):
    """
    Return Surface resized to twice its size.

    An optional destination surface can be provided. use_gl (keyword) is
    forwarded to scale(): None (default) follows the module global
    (set_use_gl), True returns a GLTransform descriptor, False
    forces the pygame-compatible CPU path.
    """
    return scale(surface, (surface.width*2, surface.height*2), dest, use_gl)


def flip(surface, xbool=True, ybool=False, use_gl=None):
    """
    Return Surface that is flipped horizontally, vertically, or both.

    use_gl (keyword) selects the transform path for this call: None
    (default) follows the module global (set_use_gl), True returns a
    GLTransform descriptor (GPU flip via negative sprite scale at blit time),
    False forces the pygame-compatible CPU (rasterized Surface) path.
    """
    if use_gl is None:
        use_gl = _use_gl
    if use_gl:
        return GLTransform(surface, 0,
                            -1 if xbool else 1, -1 if ybool else 1,
                            surface.width, surface.height)
    surf = Surface((surface.width, surface.height), Const.SRCALPHA)
    surf.saveContext()
    if xbool and ybool:
        surf.translate(surface.width, surface.height)
        surf.scale(-1, -1)
    elif xbool:
        surf.translate(surface.width, 0)
        surf.scale(-1, 1)
    elif ybool:
        surf.translate(0, surface.height)
        surf.scale(1, -1)
    surf.drawImage(surface.canvas, 0, 0)
    surf.restoreContext()
    surf._colorkey = surface._colorkey
    surf._alpha = surface._alpha
    return surf

# __pragma__ ('nokwargs')

