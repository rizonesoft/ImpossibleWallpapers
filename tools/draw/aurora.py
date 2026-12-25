"""Aurora: one ribbon of light that comes from the horizon and passes over the land. One place, by day and by night."""
import numpy

from .paint import blur, light, mix, waves

HORIZON = .80     # everything is measured in heights of the picture
# How near, where it stands, how it leans, and its foot seen from above: (across, away).
WIDE = .62, 1.18, .07, [(-7.5, 8.5), (-3, 7.2), (1.2, 6), (2.1, 4.4), (.6, 3.35), (-1.05, 2.85), (-1.12, 2.15), (-.1, 1.75), (.85, 1.45), (1.5, 1.05), (2, .7)], 1.15, .80
TALL = .42, .23, .05, [(-2.2, 7), (-.4, 6), (1.25, 4.9), (1.35, 3.6), (.1, 2.95), (-.72, 2.5), (-.62, 1.95), (.15, 1.62), (.95, 1.5), (1.9, 1.35)], .95, .62


def ribbon(wide, high, near, stands, lean, foot, up, over):
    """Light by place, green below and violet above. The ribbon is seen in perspective: far away it is low and small, and where it turns to the eye its light adds up."""
    count = wide * 24
    along = numpy.linspace(0, 1, count)
    points = numpy.array(foot, float)
    points = numpy.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    n = numpy.minimum((along * (len(foot) - 1)).astype(int), len(foot) - 2)
    t = (along * (len(foot) - 1) - n)[:, None]
    a, b, c, d = (points[n + k] for k in range(4))
    way = (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) / 2     # a smooth curve through the points
    step = numpy.hypot(*numpy.gradient(way, axis=0).T)
    s = numpy.cumsum(step)
    away = way[:, 1] + .16 * waves(s, 51, 3, 1.3)
    x = (stands + near * (way[:, 0] + .10 * waves(s, 41, 3, 1.1)) / away) * high
    y = HORIZON - near * (over + .03 * waves(s, 71, 2, 1.2)) / away
    tall = near * up / away * (1 + .35 * waves(s, 61, 3, 2))
    shine = numpy.clip((.62 + .5 * waves(s, 31, 3, .9)) * (.72 + .42 * waves(s, 121, 4, 8)), 0, None) * .55 * step * near / away * high
    shine *= numpy.clip(along / .12, 0, 1) * numpy.clip((1 - along) / .12, 0, 1)
    deep = .030 * near / away * high * numpy.random.default_rng(5).normal(0, 1, count)     # its rays do not all stand in one line
    found = numpy.zeros((high, wide, 2), numpy.float32)
    for row in range(high):
        at = (y - (row + .5) / high) / tall
        here = (at > -.2) & (at < 4.5)
        if not here.any():
            continue
        h = at[here]
        glow = numpy.where(h < 0, numpy.exp(-(h / .045) ** 2), numpy.exp(-h * 2.1)) * shine[here]
        place = x[here] + lean * (y[here] - (row + .5) / high) * high + deep[here] * h
        left = numpy.floor(place).astype(int)
        part, violet = place - left, numpy.clip(h * 1.15, 0, 1)
        for colour, much in enumerate((glow * (1 - violet) ** 1.1, glow * violet * 1.35)):
            for column, weight in ((left, much * (1 - part)), (left + 1, much * part)):
                inside = (column >= 0) & (column < wide)
                found[row, :, colour] += numpy.bincount(column[inside], weight[inside], wide)
    return found


def draw(wide, high):
    """{"light": ..., "dark": ...}"""
    x, y = numpy.meshgrid((numpy.arange(wide) + .5) / high, (numpy.arange(high) + .5) / high)
    glow = ribbon(wide, high, *(TALL if high > wide else WIDE))
    glow = numpy.where(glow > 2.2, 2.2 + (glow - 2.2) / (1 + (glow - 2.2) / 1.2), glow)     # an edge seen from the side glows, it does not burn
    unit = wide / 900 if high > wide else high / 1440
    soft = lambda *by: numpy.stack([blur(glow[..., k], *(unit * n for n in by)) for k in range(2)], -1)
    glow = .75 * soft(3, 6) + .35 * soft(14, 26) + .35 * soft(70, 80)
    sky, low = numpy.clip(y / HORIZON, 0, 1), lambda reach: numpy.clip((y - HORIZON + reach) / reach, 0, 1)
    dark = mix(mix(light("#050a1c"), light("#0b1f3a"), sky ** 1.6), light("#1b4a5c"), low(.22) ** 2.5 * .8)
    dark = dark + 1.12 * (1 - numpy.exp(-1.25 * glow[..., :1] * (.10, 1, .55) - glow[..., 1:] * (.62, .16, 1))) * (1 - dark)
    day = mix(mix(light("#c3d8f0"), light("#e9ecf7"), sky ** 1.2), light("#fbe3d2"), low(.34) ** 1.6)
    day = mix(day, light("#ae98e8"), (1 - numpy.exp(-2.2 * glow[..., 1])) * .92)
    day = mix(day, light("#5fcbb2"), (1 - numpy.exp(-2.6 * glow[..., 0])) * .95)
    for k, (seed, top, rough, often, night, morning) in enumerate(((210, .785, .05, 2.2, "#0d2a3c", "#b9c3dc"), (330, .83, .06, 1.7, "#081a2a", "#93a4c6"), (450, .90, .07, 1.3, "#040d18", "#6c80a8"))):
        ridge = top - rough * waves(x[0], seed, 7, often)
        hill, mist = numpy.clip((y - ridge) * high + .5, 0, 1), numpy.exp(-(y - ridge) * (9 - 2 * k))
        dark = mix(dark, light(night) * (1 + 1.2 * mist[..., None]), hill)
        day = mix(day, mix(light(morning), light("#f6e6e2"), mist * .35), hill)
    return {"light": day, "dark": dark}
