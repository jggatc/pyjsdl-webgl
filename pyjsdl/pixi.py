"""
**Pixi module**

The module provides a wrapper to the Pixi.js WebGL library.
The library is loaded from lib/pixi.js via a script tag in the page.
"""


# __pragma__ ('skip')
__pragma__ = lambda *args: None
__new__ = lambda o: o
PIXI = None
document = None
window = None
console = None
Object = None
Array = None
# __pragma__ ('noskip')


class Pixi:
    """
    Pixi.js backend singleton.

    Owns the Pixi Application, root stage, and a cached white texture.
    """

    app = None
    stage = None
    ready = False
    _white_tex = None
    _init_error = None
    _proto_cleaned = False
    _sprite_pool = []

    @classmethod
    def _clean_array_proto(cls):
        """
        Make Transcrypt's Array.prototype additions non-enumerable.

        Run once before the first Pixi Application is constructed to prevent
        Pixi's for..in array iteration from breaking Application.init.
        """
        if cls._proto_cleaned:
            return
        cls._proto_cleaned = True
        keys = Object['keys'](Array.prototype)
        for k in keys:
            f = Array.prototype[k]
            desc = __new__(Object)
            desc.value = f
            desc.enumerable = False
            desc.configurable = True
            desc.writable = True
            Object['defineProperty'](Array.prototype, k, desc)

    @classmethod
    def init(cls, canvas, width, height, on_ready):
        """
        Create the Pixi Application bound to canvas and begin async init.

        Arguments include canvas element, width, height, and on_ready callback.
        app.stage is available synchronously after construction; rendering
        no-ops until the renderer is ready, then on_ready is called.
        """
        cls._clean_array_proto()
        cls.app = __new__(PIXI.Application())
        cls.stage = cls.app.stage
        cls._sprite_pool = []
        cls.app.init(cls._opts(canvas, width, height)).then(
            lambda: cls._ready(on_ready)
        ).catch(lambda err: console.log('Pixi init error:', err))
        return cls

    @staticmethod
    def _opts(canvas, width, height):
        opts = __new__(Object)
        opts.canvas = canvas
        opts.width = width
        opts.height = height
        opts.backgroundColor = 0
        opts.antialias = False
        opts.preference = 'webgl'
        opts.resolution = 1
        return opts

    @classmethod
    def _ready(cls, on_ready):
        cls.ready = True
        if on_ready:
            on_ready()

    @classmethod
    def clear_stage(cls):
        """
        Recycle the previous frame's sprites and clear the stage.

        Called at the start of a new frame before the user callback re-adds
        the scene. Sprites are reset and pooled for reuse.
        """
        children = cls.stage.children
        snap = []
        i = 0
        while i < children.length:
            snap.append(children[i])
            i += 1
        pool = cls._sprite_pool
        wt = cls.white_texture()
        for child in snap:
            if hasattr(child, 'anchor'):
                child.alpha = 1
                child.tint = 0xFFFFFF
                child.rotation = 0
                child.scale.set(1, 1)
                child.anchor.set(0, 0)
                child.position.set(0, 0)
                child.texture = wt
                pool.append(child)
        cls.stage.removeChildren()

    @classmethod
    def render(cls):
        """
        Render the stage to the visible WebGL canvas.

        Drawn every RAF tick.
        """
        if cls.ready:
            cls.app.renderer.render(cls.stage)

    @classmethod
    def white_texture(cls):
        """
        Return the cached 1x1 white texture, creating it lazily.

        Used by the display surface for solid fills.
        """
        if cls._white_tex is None:
            cls._white_tex = PIXI.Texture['from'](cls._white_canvas())
        return cls._white_tex

    @staticmethod
    def texture_from(canvas):
        """
        Create a GPU texture mirroring a 2D canvas.

        To refresh the texture after the canvas is mutated, call
        texture.source.update().
        """
        return PIXI.Texture['from'](canvas)

    @classmethod
    def sprite(cls, texture):
        """
        Return a Pixi Sprite for texture, added to the stage.

        Reuses a pooled sprite when available, otherwise constructs a new one.
        """
        pool = cls._sprite_pool
        if len(pool):
            s = pool.pop()
            s.texture = texture
        else:
            s = __new__(PIXI.Sprite(texture))
        cls.stage.addChild(s)
        return s

    @staticmethod
    def graphics():
        """
        Create a Pixi Graphics object.

        A GPU vector-draw target backing the display surface's draw.* calls.
        """
        return __new__(PIXI.Graphics())

    @staticmethod
    def sub_texture(source, x, y, width, height):
        """
        Return a texture sharing source's pixels showing only the given
        sub-rectangle.

        Used for area-limited blits. The source's GPU texture is shared, so
        no pixels are re-uploaded.
        """
        opts = __new__(Object)
        opts.source = source.source
        opts.frame = __new__(PIXI.Rectangle(x, y, width, height))
        return __new__(PIXI.Texture(opts))

    @classmethod
    def extract_canvas(cls, target, x, y, w, h):
        """
        Re-render target to a fresh 2D canvas and return it.

        Arguments include target, x, y, width, and height of the region.
        Renders to an off-screen texture, so it does not depend on
        preserveDrawingBuffer.
        """
        opts = __new__(Object)
        opts.target = target
        opts.frame = __new__(PIXI.Rectangle(x, y, w, h))
        opts.resolution = 1
        return cls.app.renderer.extract.canvas(opts)

    @staticmethod
    def _white_canvas():
        canvas = document.createElement('canvas')
        canvas.width = 1
        canvas.height = 1
        ctx = canvas.getContext('2d')
        ctx.fillStyle = '#ffffff'
        ctx.fillRect(0, 0, 1, 1)
        return canvas

