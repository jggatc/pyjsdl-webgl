"""
**Surface module**

The module provides surface object.
"""

from math import pi as _pi, cos as _cos, sin as _sin
from pyjsdl.pyjsobj import HTML5Canvas
from pyjsdl.rect import Rect, rectPool
from pyjsdl.color import Color
from pyjsdl.pyjsobj import hasattr_v1 as hasattr
from pyjsdl import constants as Const
from pyjsdl.pixi import Pixi


_return_rect = True

_BLEND_ADD = 'add'
_BLEND_SUB = 'difference'
_BLEND_MULT = 'multiply'
_BLEND_MIN = 'darken'
_BLEND_MAX = 'lighten'
_BLEND_NONE = 'normal'
_BLEND_MAP = {
    Const.BLEND_ADD: _BLEND_ADD, Const.BLEND_RGB_ADD: _BLEND_ADD,
    Const.BLEND_RGBA_ADD: _BLEND_ADD,
    Const.BLEND_SUB: _BLEND_SUB, Const.BLEND_RGB_SUB: _BLEND_SUB,
    Const.BLEND_RGBA_SUB: _BLEND_SUB,
    Const.BLEND_MULT: _BLEND_MULT, Const.BLEND_RGB_MULT: _BLEND_MULT,
    Const.BLEND_RGBA_MULT: _BLEND_MULT,
    Const.BLEND_MIN: _BLEND_MIN, Const.BLEND_RGB_MIN: _BLEND_MIN,
    Const.BLEND_RGBA_MIN: _BLEND_MIN,
    Const.BLEND_MAX: _BLEND_MAX, Const.BLEND_RGB_MAX: _BLEND_MAX,
    Const.BLEND_RGBA_MAX: _BLEND_MAX,
    Const.BLEND_PREMULTIPLIED: _BLEND_NONE, Const.BLEND_ALPHA_SDL2: _BLEND_NONE,
}

_CTX_FROM_GL = {_BLEND_ADD: 'lighter', _BLEND_NONE: 'source-over'}


def _gl_blend(flags):
    """
    Return the Pixi blend-mode string for a pygame special_flags value.
    """
    if not flags:
        return _BLEND_NONE
    mode = _BLEND_MAP.get(flags)
    return mode if mode is not None else _BLEND_NONE


def _ctx_blend(flags):
    """
    Return the canvas-2D composite-operation string for special_flags.
    """
    gl = _gl_blend(flags)
    return _CTX_FROM_GL.get(gl, gl)


def _tint_value(tint):
    """
    Coerce a tint color to the packed integer Pixi sprite.tint expects.

    Accepts a Color, an (r, g, b)/(r, g, b, a) tuple, a packed
    integer, or an html/hex string.
    """
    if hasattr(tint, 'a'):
        c = tint
    else:
        c = Color(tint)
    return (c.r << 16) | (c.g << 8) | c.b


class Surface(HTML5Canvas):
    """
    Surface object.
    """

    def __init__(self, size, flags=0, *args, **kwargs):
        """
        Initialize Surface object.

        Return Surface subclassed from a Canvas implementation.
        The size argument is the dimension (width, height) of surface.
        Optional flags include SRCALPHA to instantiate a transparent surface.

        Module initialization places Surface in module's namespace.
        """
        self.width = int(size[0])
        self.height = int(size[1])
        HTML5Canvas.__init__(self, self.width, self.height)
        HTML5Canvas.resize(self, self.width, self.height)
        if not (flags & Const.SRCALPHA):
            self.setFillStyle(Color(0,0,0,255))
            self.fillRect(0, 0, self.width, self.height)
        self._display = None
        self._super_surface = None
        self._offset = (0,0)
        self._colorkey = None
        self._stroke_style = -1
        self._fill_style = -1
        self._alpha = 1.0
        self._texture = None
        self._dirty = True
        self._nonimplemented_methods()

    def __str__(self):
        s = '<{}({}x{})>'
        return s.format(self.__class__.__name__, self.width, self.height)

    def __repr__(self):
        return self.__str__()

    def _flush(self):
        """
        Ensure the GPU texture mirrors this surface's canvas, then return it.

        Called when this surface is used as a blit source. The texture is
        created once from the canvas; if the canvas has been mutated since the
        last upload (_dirty), it is re-uploaded via source.update().
        """
        if self._texture is None:
            self._texture = Pixi.texture_from(self.canvas)
        elif self._dirty:
            # __pragma__('noalias', 'update')
            self._texture.source.update()
            # __pragma__('alias', 'update', 'py_update')
        self._dirty = False
        return self._texture

    def fillRect(self, x, y, width, height):
        self._dirty = True
        HTML5Canvas.fillRect(self, x, y, width, height)

    def strokeRect(self, x, y, width, height):
        self._dirty = True
        HTML5Canvas.strokeRect(self, x, y, width, height)

    def stroke(self):
        self._dirty = True
        HTML5Canvas.stroke(self)

    def drawImage(self, image, *args):
        self._dirty = True
        HTML5Canvas.drawImage(self, image, *args)

    def putImageData(self, *args):
        self._dirty = True
        HTML5Canvas.putImageData(self, *args)

    def get_size(self):
        """
        Return width and height of surface.
        """
        return (self.width, self.height)

    def get_width(self):
        """
        Return width of surface.
        """
        return self.width

    def get_height(self):
        """
        Return height of surface.
        """
        return self.height

    def resize(self, width, height):
        """
        Resize surface.
        """
        self.width = int(width)
        self.height = int(height)
        HTML5Canvas.resize(self, self.width, self.height)

    # __pragma__ ('kwargs')

    def get_rect(self, **attr):
        """
        Return rect of the surface.

        An optional keyword argument of the rect position.
        """
        rect = Rect(0, 0, self.width, self.height)
        for key in attr.keys():
            setattr(rect, key, attr[key])
        return rect

    # __pragma__ ('nokwargs')

    def copy(self):
        """
        Return Surface that is a copy of this surface.
        """
        surface = Surface((self.width, self.height), Const.SRCALPHA)
        surface.drawImage(self.canvas, 0, 0)
        surface._colorkey = self._colorkey
        surface._alpha = self._alpha
        return surface

    def subsurface(self, rect):
        """
        Return subsurface.

        Return Surface that represents a subsurface.
        The rect argument is the area of the subsurface.
        Argument can be 't'/'f' for data sync to/from subsurface.
        """
        if rect in ('t', 'f'):
            if not self._super_surface:
                return
            if rect == 't':
                self.drawImage(self._super_surface.canvas,
                    self._offset[0], self._offset[1], self.width, self.height,
                    0, 0, self.width, self.height)
            else:
                self._super_surface.drawImage(self.canvas,
                    self._offset[0], self._offset[1])
            return
        if hasattr(rect, 'width'):
            _rect = rect
        else:
            _rect = Rect(rect)
        surf_rect = self.get_rect()
        if not surf_rect.contains(_rect):
            raise ValueError('subsurface outside surface area')
        surface = self.getSubimage(_rect.x, _rect.y, _rect.width, _rect.height)
        surface._super_surface = self
        surface._offset = (_rect.x,_rect.y)
        surface._colorkey = self._colorkey
        surface._alpha = self._alpha
        return surface

    def getSubimage(self, x, y, width, height):
        """
        Return subimage of Surface.

        Arguments include x, y, width, and height of the subimage.
        """
        surface = Surface((width,height), Const.SRCALPHA)
        surface.drawImage(self.canvas,
                          x, y, width, height, 0, 0, width, height)
        return surface

    # __pragma__ ('kwargs')
    def blit(self, surface, position, area=None, special_flags=0, tint=None):
        """
        Draw given surface on this surface at position.

        Optional area delimitates the region of given surface to draw.
        special_flags selects a blend mode (BLEND_ADD etc., see constants.py).
        tint is a GPU-only effect ignored on this canvas-2D source surface.
        """
        self._dirty = True
        if not hasattr(position, '_x'):
            x = position[0]
            y = position[1]
        else:
            x = position.x
            y = position.y
        ctx = self._ctx
        ctx.globalAlpha = surface._alpha
        if special_flags:
            ctx.globalCompositeOperation = _ctx_blend(special_flags)
        if not area:
            ctx.drawImage(surface.canvas, x, y)
            ctx.globalAlpha = 1.0
            if special_flags:
                ctx.globalCompositeOperation = 'source-over'
            if _return_rect:
                rect = rectPool.get(x, y, surface.width, surface.height)
            else:
                return None
        else:
            if not hasattr(area, '_x'):
                ax = area[0]
                ay = area[1]
                aw = area[2]
                ah = area[3]
            else:
                ax = area.x
                ay = area.y
                aw = area.width
                ah = area.height
            ctx.drawImage(surface.canvas, ax, ay, aw, ah, x, y, aw, ah)
            ctx.globalAlpha = 1.0
            if special_flags:
                ctx.globalCompositeOperation = 'source-over'
            if _return_rect:
                rect = rectPool.get(x, y, aw, ah)
            else:
                return None
        surface_rect = self.get_rect()
        changed_rect = surface_rect.clip(rect)
        rectPool.append(rect)
        return changed_rect
    # __pragma__ ('nokwargs')

    def blits(self, blit_sequence, doreturn=True):
        """
        Draw a sequence of surfaces on this surface.

        Argument blit_sequence of (source, dest), (source, dest, area), or
        (source, dest, area, special_flags). area may be None to draw the
        whole source surface. special_flags selects a blend
        mode (BLEND_ADD etc., see constants.py).
        Optional doreturn (defaults to True) to return list of rects.
        """
        self._dirty = True
        ctx = self._ctx
        if doreturn:
            rects = []
            surface_rect = self.get_rect()
        else:
            rects = None
        for blit in blit_sequence:
            surface = blit[0]
            position = blit[1]
            if not hasattr(position, '_x'):
                x = position[0]
                y = position[1]
            else:
                x = position.x
                y = position.y
            if len(blit) > 2:
                area = blit[2]
            else:
                area = None
            if area is not None:
                if not hasattr(area, '_x'):
                    ax = area[0]
                    ay = area[1]
                    aw = area[2]
                    ah = area[3]
                else:
                    ax = area.x
                    ay = area.y
                    aw = area.width
                    ah = area.height
            if len(blit) > 3:
                special_flags = blit[3]
            else:
                special_flags = 0
            ctx.globalAlpha = surface._alpha
            if special_flags:
                ctx.globalCompositeOperation = _ctx_blend(special_flags)
            if not area:
                ctx.drawImage(surface.canvas, x, y)
                if special_flags:
                    ctx.globalCompositeOperation = 'source-over'
                if doreturn:
                    rect = rectPool.get(x, y, surface.width, surface.height)
                    rects.append(surface_rect.clip(rect))
                    rectPool.append(rect)
            else:
                ctx.drawImage(surface.canvas, ax, ay, aw, ah, x, y, aw, ah)
                if special_flags:
                    ctx.globalCompositeOperation = 'source-over'
                if doreturn:
                    rect = rectPool.get(x, y, aw, ah)
                    rects.append(surface_rect.clip(rect))
                    rectPool.append(rect)
        ctx.globalAlpha = 1.0
        ctx.globalCompositeOperation = 'source-over'
        return rects

    def _blits(self, surfaces):
        self._dirty = True
        ctx = self._ctx
        for surface, rect in surfaces:
            ctx.globalAlpha = surface._alpha
            ctx.drawImage(surface.canvas, rect.x, rect.y)
        ctx.globalAlpha = 1.0

    def _blit_clear(self, surface, rect_list):
        self._dirty = True
        ctx = self._ctx
        ctx.globalAlpha = surface._alpha
        for r in rect_list:
            ctx.drawImage(surface.canvas,
                          r.x, r.y, r.width, r.height,
                          r.x, r.y, r.width, r.height)
        ctx.globalAlpha = 1.0

    def set_alpha(self, alpha):
        """
        Set surface alpha.

        Surface alpha can have values of 0 to 255, disabled by passing None.
        """
        if alpha is not None:
            _alpha = alpha/255.0
            if _alpha < 0.0:
                _alpha = 0.0
            elif _alpha > 1.0:
                _alpha = 1.0
            self._alpha = _alpha
        else:
            self._alpha = 1.0

    def get_alpha(self):
        """
        Get surface alpha value.
        """
        return int(self._alpha*255)

    def set_colorkey(self, color, flags=None):
        """
        Set surface colorkey.
        """
        if self._colorkey:
            self.replace_color((0,0,0,0),self._colorkey)
            self._colorkey = None
        if color:
            self._colorkey = Color(color)
            self.replace_color(self._colorkey)
        return None

    def get_colorkey(self):
        """
        Return surface colorkey.
        """
        if self._colorkey:
            return ( self._colorkey.r,
                     self._colorkey.g,
                     self._colorkey.b,
                     self._colorkey.a )
        else:
            return None

    def replace_color(self, color, new_color=None):
        """
        Replace color with with new_color or with alpha.
        """
        pixels = self.getImageData(0, 0, self.width, self.height)
        if hasattr(color, 'a'):
            color1 = color
        else:
            color1 = Color(color)
        if new_color is None:
            alpha_zero = True
        else:
            if hasattr(new_color, 'a'):
                color2 = new_color
            else:
                color2 = Color(new_color)
            alpha_zero = False
        if alpha_zero:
            r1,g1,b1,a1  = color1.r, color1.g, color1.b, color1.a
            a2  = 0
            data = pixels.data
            for i in range(0, len(data), 4):
                if (data[i] == r1 and data[i+1] == g1 and
                            data[i+2] == b1 and data[i+3] == a1):
                    data[i+3] = a2
        else:
            r1,g1,b1,a1 = color1.r, color1.g, color1.b, color1.a
            r2,g2,b2,a2 = color2.r, color2.g, color2.b, color2.a
            data = pixels.data
            for i in range(0, len(data), 4):
                if (data[i] == r1 and data[i+1] == g1 and
                            data[i+2] == b1 and data[i+3] == a1):
                    data[i] = r2
                    data[i+1] = g2
                    data[i+2] = b2
                    data[i+3] = a2
        self.putImageData(pixels, 0, 0, 0, 0, self.width, self.height)
        return None

    def get_at(self, pos):
        """
        Get color of a surface pixel.

        The pos argument represents x,y position of pixel.
        Return color (r,g,b,a) of a surface pixel.
        """
        pixel = self.getImageData(pos[0], pos[1], 1, 1)
        r, g, b, a = pixel.data
        return Color(r, g, b, a)

    def set_at(self, pos, color):
        """
        Set color of a surface pixel.

        The arguments represent position x,y and color of pixel.
        """
        # __pragma__ ('opov')
        if self._fill_style != color:
            # __pragma__ ('noopov')
            self._fill_style = color
            if hasattr(color, 'a'):
                _color = color
            else:
                _color = Color(color)
            self.setFillStyle(_color)
        self.fillRect(pos[0], pos[1], 1, 1)
        return None

    # __pragma__ ('kwargs')
    def fill(self, color=None, rect=None, special_flags=0):
        """
        Fill surface with color.

        Optional special_flags set a blend mode.
        """
        if special_flags:
            self._ctx.globalCompositeOperation = _ctx_blend(special_flags)
        if color is None:
            self._dirty = True
            HTML5Canvas.fill(self)
            if special_flags:
                self._ctx.globalCompositeOperation = 'source-over'
            return
        # __pragma__ ('opov')
        if self._fill_style != color:
            # __pragma__ ('noopov')
            self._fill_style = color
            if hasattr(color, 'a'):
                self.setFillStyle(color)
            else:
                self.setFillStyle(Color(color))
        if not _return_rect:
            if rect is None:
                self.fillRect(0, 0, self.width, self.height)
            else:
                self.fillRect(rect[0], rect[1], rect[2], rect[3])
            if special_flags:
                self._ctx.globalCompositeOperation = 'source-over'
            return None
        if rect is None:
            _rect = Rect(0, 0, self.width, self.height)
            self.fillRect(_rect.x, _rect.y, _rect.width, _rect.height)
        else:
            surface_rect = rectPool.get(0, 0, self.width, self.height)
            if hasattr(rect, 'width'):
                _rect = surface_rect.clip(rect)
            else:
                _rect_ = rectPool.get(rect[0],rect[1],rect[2],rect[3])
                _rect = surface_rect.clip(_rect_)
                rectPool.append(_rect_)
            rectPool.append(surface_rect)
            if _rect.width and _rect.height:
                self.fillRect(_rect.x, _rect.y, _rect.width, _rect.height)
        if special_flags:
            self._ctx.globalCompositeOperation = 'source-over'
        return _rect
    # __pragma__ ('nokwargs')

    def get_parent(self):
        """
        Return parent Surface of subsurface.
        """
        return self._super_surface

    def get_offset(self):
        """
        Return offset of subsurface in surface.
        """
        return self._offset

    def toDataURL(self, datatype=None):
        """
        Return surface data as a base64 data string.

        Optional datatype to set data format, default to 'image/png'.
        Implemented with HTML5 Canvas toDataURL method.
        """
        if not datatype:
            return self.canvas.toDataURL()
        else:
            return self.canvas.toDataURL(datatype)

    def toString(self):
        return self.__str__()

    def _nonimplemented_methods(self):
        self.convert = lambda *arg: self
        self.convert_alpha = lambda *arg: self
        self.lock = lambda *arg: None
        self.unlock = lambda *arg: None
        self.mustlock = lambda *arg: False
        self.get_locked = lambda *arg: False
        self.get_locks = lambda *arg: ()


class StageSurface:
    """
    Display back-buffer surface backed by a Pixi stage.

    Blits and fills become sprite placement on the GPU stage, which is
    cleared and re-rendered each frame. Pixel reads and snapshots re-render
    the stage to a 2D canvas.
    """

    def __init__(self, size, stage, flags=0, *args, **kwargs):
        self.width = int(size[0])
        self.height = int(size[1])
        self._stage = stage
        self._display = None
        self._super_surface = None
        self._offset = (0, 0)
        self._colorkey = None
        self._alpha = 1.0
        self._stroke_style = -1
        self._fill_style = -1
        self._graphics = None
        self._fill_color = Color((0, 0, 0))
        self._stroke_color = Color((0, 0, 0))
        self._line_width = 1
        self._nonimplemented_methods()

    def __str__(self):
        s = '<{}({}x{})>'
        return s.format(self.__class__.__name__, self.width, self.height)

    def __repr__(self):
        return self.__str__()

    def get_size(self):
        return (self.width, self.height)

    def get_width(self):
        return self.width

    def get_height(self):
        return self.height

    def resize(self, width, height):
        self.width = int(width)
        self.height = int(height)

    # __pragma__ ('kwargs')

    def get_rect(self, **attr):
        rect = Rect(0, 0, self.width, self.height)
        for key in attr.keys():
            setattr(rect, key, attr[key])
        return rect

    # __pragma__ ('nokwargs')

    # __pragma__ ('kwargs')
    def fill(self, color=None, rect=None, special_flags=0):
        """
        Fill the display with a solid color.

        Optional rect limits the fill area and special_flags sets a blend
        mode (BLEND_ADD etc.). Called with no color, fills the current
        Graphics path (the draw.py path-fill case).
        """
        if color is None:
            self._gfx().fill(self._fill_style_obj(self._fill_color))
            return None
        if hasattr(color, 'a'):
            c = color
        else:
            c = Color(color)
        if rect is None:
            x, y, w, h = 0, 0, self.width, self.height
        elif hasattr(rect, 'width'):
            x, y, w, h = rect.x, rect.y, rect.width, rect.height
        else:
            x, y, w, h = rect[0], rect[1], rect[2], rect[3]
        sprite = Pixi.sprite(Pixi.white_texture())
        sprite.tint = (c.r << 16) | (c.g << 8) | c.b
        sprite.alpha = c.a / 255.0
        sprite.position.set(x, y)
        sprite.scale.set(w, h)
        if special_flags:
            sprite.blendMode = _gl_blend(special_flags)
        if _return_rect:
            return Rect(x, y, w, h)
        return None
    # __pragma__ ('nokwargs')

    # __pragma__ ('kwargs')
    def blit(self, source, position, area=None, special_flags=0, tint=None):
        """
        Draw given surface on the display at position (a GPU sprite).

        Optional area draws only that sub-rectangle of source. special_flags
        sets a blend mode (BLEND_ADD etc.). tint is a GPU-only color
        multiply applied to the sprite. If source is a GLTransform descriptor
        (transform with GL mode active), it is placed with GPU rotation/scale
        and area is not supported.
        """
        if hasattr(position, '_x'):
            x, y = position.x, position.y
        else:
            x, y = position[0], position[1]
        blend = _gl_blend(special_flags) if special_flags else None
        tintv = _tint_value(tint) if tint is not None else None
        if hasattr(source, '_is_gl_transform') and source._is_gl_transform:
            tex = source.source._flush()
            sprite = Pixi.sprite(tex)
            sprite.anchor.set(0.5, 0.5)
            sprite.position.set(x + source.disp_w/2, y + source.disp_h/2)
            sprite.rotation = source.rotation
            sprite.scale.set(source.scale_x, source.scale_y)
            sprite.alpha = source.alpha
            if blend:
                sprite.blendMode = blend
            if tintv is not None:
                sprite.tint = tintv
            if _return_rect:
                return Rect(x, y, source.disp_w, source.disp_h)
            return None
        if area is not None:
            if hasattr(area, 'width'):
                ax, ay, aw, ah = area.x, area.y, area.width, area.height
            else:
                ax, ay, aw, ah = area[0], area[1], area[2], area[3]
            tex = Pixi.sub_texture(source._flush(), ax, ay, aw, ah)
            w, h = aw, ah
        else:
            tex = source._flush()
            w, h = source.width, source.height
        sprite = Pixi.sprite(tex)
        sprite.position.set(x, y)
        sprite.alpha = source._alpha
        if blend:
            sprite.blendMode = blend
        if tintv is not None:
            sprite.tint = tintv
        if _return_rect:
            return Rect(x, y, w, h)
        return None
    # __pragma__ ('nokwargs')

    def _blits(self, surfaces):
        """
        Batched blit used by sprite.Group.draw.
        """
        for surface, rect in surfaces:
            self.blit(surface, (rect.x, rect.y))

    def _blit_clear(self, surface, rect_list):
        """
        Dirty-rect erase used by sprite.Group.clear.

        No-op on the display stage: the stage is cleared each frame, so
        last frame's sprites are already gone.
        """
        pass

    def _gfx(self):
        g = self._graphics
        if g is None:
            g = Pixi.graphics()
            self._graphics = g
            self._stage.addChild(g)
        elif g.parent is None:
            # __pragma__('noalias', 'clear')
            g.clear()
            # __pragma__('alias', 'clear', 'py_clear')
            self._stage.addChild(g)
        return g

    @staticmethod
    def _fill_style_obj(color):
        o = __new__(Object)
        o.color = (color.r << 16) | (color.g << 8) | color.b
        o.alpha = color.a / 255.0
        return o

    def _stroke_style_obj(self):
        o = __new__(Object)
        o.width = self._line_width
        c = self._stroke_color
        o.color = (c.r << 16) | (c.g << 8) | c.b
        o.alpha = c.a / 255.0
        return o

    def setFillStyle(self, style):
        self._fill_color = style

    def setStrokeStyle(self, style):
        self._stroke_color = style

    def setLineWidth(self, width):
        self._line_width = width

    def beginPath(self):
        self._gfx().beginPath()

    def moveTo(self, x, y):
        self._gfx().moveTo(x, y)

    def lineTo(self, x, y):
        self._gfx().lineTo(x, y)

    def closePath(self):
        self._gfx().closePath()

    def arc(self, x, y, radius, startAngle, endAngle, counterclockwise):
        span = endAngle - startAngle
        if counterclockwise:
            if span > 0:
                span = span - 2*_pi
        else:
            if span < 0:
                span = span + 2*_pi
        n = int(abs(span) / (2*_pi) * 64)
        if n < 8:
            n = 8
        gfx = self._gfx()
        for i in range(n + 1):
            a = startAngle + span * i / n
            px = x + radius * _cos(a)
            py = y + radius * _sin(a)
            if i == 0:
                gfx.moveTo(px, py)
            else:
                gfx.lineTo(px, py)

    def stroke(self):
        self._gfx().stroke(self._stroke_style_obj())

    def fillRect(self, x, y, width, height):
        gfx = self._gfx()
        gfx.beginPath()
        gfx.rect(x, y, width, height)
        gfx.fill(self._fill_style_obj(self._fill_color))

    def strokeRect(self, x, y, width, height):
        gfx = self._gfx()
        gfx.beginPath()
        gfx.rect(x, y, width, height)
        gfx.stroke(self._stroke_style_obj())

    def saveContext(self):
        self._gfx().save()

    def restoreContext(self):
        self._gfx().restore()

    def translate(self, x, y):
        self._gfx().translate(x, y)

    def scale(self, x, y):
        self._gfx().scale(x, y)

    def set_alpha(self, alpha):
        if alpha is not None:
            _alpha = alpha / 255.0
            if _alpha < 0.0:
                _alpha = 0.0
            elif _alpha > 1.0:
                _alpha = 1.0
            self._alpha = _alpha
        else:
            self._alpha = 1.0

    def get_alpha(self):
        return int(self._alpha * 255)

    def set_colorkey(self, color, flags=None):
        """
        Set the display colorkey.

        The colorkey is stored and applied to copy/subsurface snapshots;
        it has no live effect on the display itself.
        """
        if color:
            self._colorkey = Color(color)
        else:
            self._colorkey = None
        return None

    def get_colorkey(self):
        """Return the display colorkey (r,g,b,a), or None."""
        if self._colorkey:
            return (self._colorkey.r, self._colorkey.g,
                    self._colorkey.b, self._colorkey.a)
        return None

    def toString(self):
        return self.__str__()

    def _extract_canvas(self):
        """
        Snapshot the composited stage to a fresh 2D canvas (sync).
        """
        return Pixi.extract_canvas(self._stage, 0, 0, self.width, self.height)

    def _apply_colorkey(self, surface):
        if self._colorkey:
            surface.replace_color(self._colorkey)
        surface._colorkey = self._colorkey
        surface._alpha = self._alpha

    def get_at(self, pos):
        """
        Get color of a display pixel.

        The pos argument represents x,y position of pixel.
        Return color (r,g,b,a) of a display pixel.
        Each call re-renders the stage to a 2D canvas, so use sparingly.
        """
        if not Pixi.ready:
            return Color(0, 0, 0, 0)
        c = self._extract_canvas()
        d = c.getContext('2d').getImageData(pos[0], pos[1], 1, 1).data
        return Color(d[0], d[1], d[2], d[3])

    def set_at(self, pos, color):
        """
        Set color of a display pixel.

        The arguments represent position x,y and color of pixel.
        Per-frame like fill/blit/draw; re-issue each frame to persist.
        """
        self.fill(color, Rect(pos[0], pos[1], 1, 1))
        return None

    def toDataURL(self, datatype=None):
        """
        Return the composited display as a base64 data string.

        Optional datatype to set data format, default to 'image/png'.
        Renders the stage to an off-screen 2D canvas and calls its
        toDataURL, so it does not depend on preserveDrawingBuffer.
        """
        if not Pixi.ready:
            return ''
        c = self._extract_canvas()
        if not datatype:
            return c.toDataURL()
        else:
            return c.toDataURL(datatype)

    def copy(self):
        """
        Return a source Surface that is a snapshot of the composited display.

        Renders the stage to a 2D canvas, then drawImages it onto a fresh
        source Surface (which then owns its own canvas + lazy GPU texture),
        mirroring Surface.copy.
        """
        surface = Surface((self.width, self.height), Const.SRCALPHA)
        if not Pixi.ready:
            return surface
        c = self._extract_canvas()
        surface.drawImage(c, 0, 0)
        self._apply_colorkey(surface)
        return surface

    def subsurface(self, rect):
        """
        Return a subsurface (a snapshot) of a display region.

        The rect argument is the area of the subsurface.
        Returns a copy of the composited stage within rect; re-call to
        refresh. The 't'/'f' pixel-sync args are not supported.
        """
        if hasattr(rect, 'width'):
            _rect = rect
        else:
            _rect = Rect(rect)
        if not self.get_rect().contains(_rect):
            raise ValueError('subsurface outside surface area')
        surface = Surface((_rect.width, _rect.height), Const.SRCALPHA)
        surface._super_surface = self
        surface._offset = (_rect.x, _rect.y)
        if Pixi.ready:
            c = Pixi.extract_canvas(self._stage, _rect.x, _rect.y,
                                    _rect.width, _rect.height)
            surface.drawImage(c, 0, 0)
        self._apply_colorkey(surface)
        return surface

    def getImageData(self, x, y, width, height):
        """
        Return the composited display pixels as a browser ImageData.

        Arguments include x, y, width, and height of the region.
        Each call re-renders the stage to a 2D canvas. Undrawn areas read
        as the renderer background color (opaque black by default).
        """
        if not Pixi.ready:
            return __new__(ImageData)(width, height)
        c = self._extract_canvas()
        return c.getContext('2d').getImageData(x, y, width, height)

    def putImageData(self, *args):
        """
        Not supported on the display surface.
        """
        raise NotImplementedError(
            'blit_array/putImageData to the display surface is not supported '
            '(the display is stage-backed, not a pixel buffer); use '
            'surfarray.make_surface(array) then blit the resulting source '
            'Surface to the display')

    def _nonimplemented_methods(self):
        self.convert = lambda *arg: self
        self.convert_alpha = lambda *arg: self
        self.lock = lambda *arg: None
        self.unlock = lambda *arg: None
        self.mustlock = lambda *arg: False


def bounding_rect_return(setting):
    """
    Bounding rect return.

    Set whether surface blit/fill functions return bounding Rect.
    Setting (bool) defaults to True on module initialization.
    """
    global _return_rect
    _return_rect = setting

