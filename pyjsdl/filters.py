"""
**Filters module**

The module provides constructors for the Pixi filters in the core build
(lib/pixi.js): BlurFilter, AlphaFilter, ColorMatrixFilter, and NoiseFilter.
Each function returns a filter object to pass to display.set_filter().
The @pixi/filters extras (DropShadowFilter, GlowFilter) are not included.
"""


# __pragma__ ('skip')
__pragma__ = lambda *args: None
__new__ = lambda o: o
PIXI = None
# __pragma__ ('noskip')


def blur(strength=4, quality=4):
    """
    Return a Pixi BlurFilter.

    Arguments strength is the blur radius in pixels and quality is the
    number of passes.
    """
    f = __new__(PIXI.BlurFilter())
    f.strength = strength
    f.quality = quality
    return f


def alpha(value=1):
    """
    Return a Pixi AlphaFilter.
    
    Argument value multiplies the stage's alpha.
    """
    f = __new__(PIXI.AlphaFilter())
    f.alpha = value
    return f


def noise(seed=0, amount=0.5):
    """
    Return a Pixi NoiseFilter.

    Arguments seed selects the noise pattern and amount is the noise strength
    (0 = none, 1 = maximum).
    """
    f = __new__(PIXI.NoiseFilter())
    f.seed = seed
    f.noise = amount
    return f


def color_matrix():
    """
    Return a Pixi ColorMatrixFilter.
    
    Call its methods: f.saturate(-1, False), f.sepia(True), f.negative(False),
    f.hue(90, False). For common presets use functions grayscale, black_and_white,
    sepia, invert, brightness, contrast, saturate, and hue.
    """
    return __new__(PIXI.ColorMatrixFilter())


def grayscale(amount=1.0):
    """
    Return a ColorMatrixFilter desaturating by amount.

    Argument amount is the degree of desaturation (0=full color, 1=full gray).
    """
    f = __new__(PIXI.ColorMatrixFilter())
    f.saturate(-amount, False)
    return f


def black_and_white():
    """
    Return a ColorMatrixFilter reducing the stage to luminance-weighted
    black & white.
    """
    f = __new__(PIXI.ColorMatrixFilter())
    f.blackAndWhite(False)
    return f


def sepia():
    """Return a ColorMatrixFilter applying a full sepia tone."""
    f = __new__(PIXI.ColorMatrixFilter())
    f.sepia(False)
    return f


def invert():
    """
    Return a ColorMatrixFilter inverting all colors.
    """
    f = __new__(PIXI.ColorMatrixFilter())
    f.negative(False)
    return f


def brightness(amount=1.0):
    """Return a ColorMatrixFilter scaling brightness (1 = unchanged, >1 brighter, <1 darker)."""
    f = __new__(PIXI.ColorMatrixFilter())
    f.brightness(amount, False)
    return f


def contrast(amount=1.0):
    """Return a ColorMatrixFilter scaling contrast (1 = unchanged)."""
    f = __new__(PIXI.ColorMatrixFilter())
    f.contrast(amount, False)
    return f


def saturate(amount=1.0):
    """Return a ColorMatrixFilter scaling saturation (0 = grayscale, 1 = normal, >1 = more)."""
    f = __new__(PIXI.ColorMatrixFilter())
    f.saturate(amount, False)
    return f


def hue(rotation=0.0):
    """Return a ColorMatrixFilter rotating hue by rotation radians."""
    f = __new__(PIXI.ColorMatrixFilter())
    f.hue(rotation, False)
    return f

