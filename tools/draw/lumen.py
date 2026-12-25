"""Lumen: the impossible shape of the logo as four ribbons of light, over the floor of an empty room. One room, by day and by night."""
import re

import numpy
from PIL import Image, ImageDraw

from .paint import blur, light

# The four ribbons of the logo of Impossible Brand, in its square of 368, and the two colours of each: from where it comes to where it goes under the next.
RIBBONS = {
    "top": ("M96 0H296c11 0 21.3 5.7 27.1 15l39.5 63.2C356.8 69.6 347 64 336 64H128V240H64V32C64 14.3 78.3 0 96 0Z", "#5ce6f7", "#22b4e8"),
    "right": ("M368 96V296c0 11-5.7 21.3-15 27.1l-63.1 39.5C298.4 356.8 304 347 304 336V128H128V64H336C353.7 64 368 78.3 368 96Z", "#35a6f2", "#1b6fe0"),
    "bottom": ("M304 128V336c0 17.7-14.3 32-32 32H72c-11 0-21.3-5.7-27.1-15L5.4 289.8C11.2 298.4 21 304 32 304H240V128Z", "#1558d6", "#1e7be4"),
    "left": ("M240 240V304H32C14.3 304 0 289.7 0 272V72c0-11 5.7-21.3 15-27.1L78.2 5.4C69.6 11.2 64 21 64 32V240Z", "#1d79e4", "#2a9aee")}


def outline(drawing):
    """The points of a path of an SVG that has only M, L, H, V, C and Z in it."""
    parts, points, x, y, n, what = re.findall(r"[A-Za-z]|-?\d*\.?\d+", drawing), [], 0, 0, 0, ""
    while n < len(parts):
        if parts[n].isalpha():
            what, n = parts[n], n + 1
            if what in "Zz":
                continue
        much = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6}[what.lower()]
        v, n, own = [float(p) for p in parts[n:n + much]], n + much, what.islower()
        if what in "Hh":
            v = [v[0] + x * own, y]
        elif what in "Vv":
            v = [x, v[0] + y * own]
        else:
            v = [value + (x, y)[k % 2] * own for k, value in enumerate(v)]
        if much == 6:
            curve = numpy.array([x, y, *v]).reshape(4, 2)
            t = numpy.linspace(0, 1, 24)[1:, None]
            points += [tuple(p) for p in (1 - t) ** 3 * curve[0] + 3 * t * (1 - t) ** 2 * curve[1] + 3 * t * t * (1 - t) * curve[2] + t ** 3 * curve[3]]
        else:
            points.append(tuple(v))
        x, y = v[-2:]
    return points


def place(wide, high):
    """The side of the logo, the middle of it and the line where the wall goes over into the floor, in pixels."""
    return (.70 * wide, .5 * wide, .53 * high, .80 * high) if high > wide else (.50 * high, .685 * wide, .415 * high, .80 * high)


def draw(wide, high):
    """{"light": ..., "dark": ...}"""
    size, middle, top, floor = place(wide, high)
    unit, near = size / 368, size / .50     # near: the light reaches as far as the shape is large
    x, y = numpy.meshgrid(numpy.arange(wide, dtype=numpy.float32), numpy.arange(high, dtype=numpy.float32))
    u, v = (x - middle) / unit + 184, (y - top) / unit + 184
    ramp = lambda value, a, b: numpy.clip((value - a) / (b - a), 0, 1)
    along = {"top": ramp(.55 * (368 - u) + v, 40, 470), "right": ramp(v, 64, 362), "bottom": ramp(304 - u, 0, 299), "left": ramp(304 - v, 0, 299)}
    under = {"top": ramp(v, 196, 240) * (u < 128), "right": ramp(172 - u, 0, 44) * (v < 128), "bottom": ramp(172 - v, 0, 44) * (u > 240), "left": ramp(u, 196, 240) * (v > 240)}
    shape, cover = numpy.zeros((high, wide, 3)), numpy.zeros((high, wide))
    for name, (drawing, first, last) in RIBBONS.items():
        large = Image.new("L", (wide * 3, high * 3))
        ImageDraw.Draw(large).polygon([(((a - 184) * unit + middle) * 3, ((b - 184) * unit + top) * 3) for a, b in outline(drawing)], fill=255)
        mask = numpy.asarray(large.resize((wide, high), Image.Resampling.BOX), numpy.float64) / 255
        core = numpy.clip((blur(mask, 7 * unit, 7 * unit) - .5) * 2, 0, 1) ** .8     # a tube of light: bright in its middle, thin at the rim
        colour = light(first) + (light(last) - light(first)) * along[name][..., None]
        glow = colour * ((.60 + .80 * core) * (1 - .62 * under[name]))[..., None] + (.10 * core * (1 - .7 * under[name]))[..., None]
        shape = shape * (1 - mask[..., None]) + mask[..., None] * glow
        cover = numpy.maximum(cover, mask)
    around = lambda reach, of=shape: numpy.stack([blur(of[..., k], reach * near, reach * near) for k in range(3)], -1)
    close, room, wideglow = around(.012), around(.05), around(.19)
    mirror = numpy.clip((2 * floor - numpy.arange(high)), 0, high - 1).astype(int)
    below = around(.018, shape[mirror])
    edge = numpy.clip((y - floor) / (size / 150) + .5, 0, 1)     # the wall goes over into the floor, without a hard line
    ground = (edge * edge * (3 - 2 * edge))[..., None]
    far, depth = numpy.hypot((x - middle) / near, (y - top) / near)[..., None], numpy.clip((y - floor) / (high - floor), 0, 1)[..., None]
    cover = cover[..., None]
    dark = light("#0a0d1c") * (1.1 - .35 * numpy.clip(far, 0, 1.6)) * (1 - ground) + light("#070914") * (1.2 - .6 * depth) * ground
    dark = dark + (.55 * wideglow + .34 * room) * (1 - ground) + (.40 * wideglow + .42 * below * (1 - .75 * depth)) * ground
    dark = dark * (1 - cover) + cover * shape * 1.08 + .30 * close * (1 - cover)
    day = light("#f4f6fa") * (1.02 - .10 * numpy.clip(far, 0, 1.8)) * (1 - ground) + light("#e4e9f2") * (1.02 - .10 * depth) * ground
    most = lambda glow: glow.max(-1, keepdims=True)
    tint = lambda glow, much: 1 - much * (1 - glow / (most(glow) + 1e-6)) * numpy.clip(most(glow), 0, 1)
    day = day * tint(wideglow, 1) * tint(room, .55) * (1 - ground + ground * tint(below * (1 - .6 * depth), .8))
    shade = numpy.roll(blur(cover[..., 0], .03 * near, .03 * near), (int(.03 * near), int(-.012 * near)), (0, 1))[..., None]
    day = day * (1 - .10 * shade * (1 - ground))
    return {"light": day * (1 - cover) + cover * numpy.clip(shape * .95 + .06, 0, 1), "dark": 1 - numpy.exp(-1.25 * dark)}
