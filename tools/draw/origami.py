"""Origami: one sheet of paper with a few long folds. By day the light falls on it from the upper left, and by night from a lamp at the lower right."""
import numpy

from .paint import blur, light

# Each fold is a line through (x, y) at an angle, and how far the sheet turns there. In heights of the picture, from its middle.
WIDE = (.30, .05, 62, .34), (.52, -.12, 118, -.30), (.05, .22, 24, .20), (.66, .20, 38, .22), (-.42, .40, 152, -.16), (.12, -.44, 8, -.15)
TALL = (.02, .16, 62, .34), (.12, .02, 118, -.30), (-.10, .30, 24, .20), (.10, .33, 38, .22), (-.16, .44, 152, -.16), (.02, -.10, 8, -.15)
DAY, NIGHT = (-.62, -.55, .62), (.70, .45, .55)


def sheet(x, y, folds):
    """The height of the sheet and the way each place of it looks."""
    height, across, down = .10 * x - .05 * y, numpy.full_like(x, .10), numpy.full_like(x, -.05)
    for left, top, angle, turn in folds:
        nx, ny = -numpy.sin(numpy.radians(angle)), numpy.cos(numpy.radians(angle))
        far = (x - left) * nx + (y - top) * ny
        bend = numpy.sqrt(far * far + .0011 ** 2)     # paper does not break: a fold is a very small bend
        height, across, down = height + turn * bend, across + turn * far / bend * nx, down + turn * far / bend * ny
    up = 1 / numpy.sqrt(across * across + down * down + 1)
    return height, numpy.stack([-across * up, -down * up, up], -1)


def lit(height, looks, lamp):
    """How much light each place of the sheet has from a wide lamp, from 0 to 1."""
    high, wide = height.shape
    lamp = numpy.array(lamp) / numpy.linalg.norm(lamp)
    clear = numpy.ones_like(height)     # how much of the lamp the sheet itself leaves free
    for k in range(1, 33):
        way = .002 * k ** 1.35
        column = numpy.clip((numpy.arange(wide) + lamp[0] * way * high).astype(int), 0, wide - 1)
        row = numpy.clip((numpy.arange(high) + lamp[1] * way * high).astype(int), 0, high - 1)
        clear = numpy.minimum(clear, numpy.clip(1 - (height[numpy.ix_(row, column)] - height - lamp[2] * way) / (.16 * way + .001), 0, 1))
    unit = high / 1440
    shine = numpy.clip(looks @ lamp, 0, None) * (.25 + .75 * blur(clear, 2 * unit, 2 * unit))
    least, most = numpy.percentile(shine, [1, 99])
    return (shine - least) / (most - least)


def draw(wide, high):
    """{"light": ..., "dark": ...}"""
    aspect, unit = wide / high, high / 1440
    x, y = numpy.meshgrid((numpy.arange(wide) + .5) / high - aspect / 2, (numpy.arange(high) + .5) / high - .5)
    height, looks = sheet(x, y, TALL if high > wide else WIDE)
    valley = sum(much * numpy.clip(blur(height, reach * high, reach * high) - height, -.2, .2) / reach for much, reach in ((.5, .02), (.3, .06), (.2, .15)))
    valley = .55 * numpy.clip(valley, -.1, .25)
    near = lambda side: numpy.clip(1 - .35 * numpy.hypot(x + side * aspect * .35, y + .35), 0, 1)
    fibre = blur(numpy.random.default_rng(3).normal(0, 1, (high, wide)), 1.2 * unit, 1.2 * unit)
    fibre = 1 + .006 * fibre / fibre.std()

    def paper(shown, low, middle, top):
        shown = numpy.clip(shown, 0, 1)[..., None]
        low, middle, top = light(low), light(middle), light(top)
        return numpy.where(shown < .5, low + (middle - low) * shown * 2, middle + (top - middle) * (shown * 2 - 1)) * fibre[..., None]
    return {"light": paper((.16 + .74 * lit(height, looks, DAY)) * (.72 + .28 * near(1)) - valley, "#c9beb3", "#ebe4da", "#fdfaf5"),
            "dark": paper((.10 + .72 * lit(height, looks, NIGHT)) * (.45 + .55 * near(-1)) - valley, "#0f1013", "#24262b", "#4a4d55")}
