"""What the drawn designs share. A picture is an array of light, height by width by three, and becomes sRGB at the end."""
import numpy
from PIL import Image


def light(colour):
    """The light of a colour such as #0b1f3a."""
    return (numpy.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)]) / 255) ** 2.2


def mix(a, b, part):
    return a + (b - a) * part[..., None]


def blur(values, across, down):
    """Soft by so many pixels. The edge goes on outside, so no frame grows along it."""
    high, wide = values.shape
    over, beside = high // 4, wide // 4
    known = numpy.fft.rfft2(numpy.pad(values, ((over, over), (beside, beside)), "edge"))
    y, x = numpy.fft.fftfreq(high + 2 * over)[:, None], numpy.fft.rfftfreq(wide + 2 * beside)[None]
    soft = numpy.fft.irfft2(known * numpy.exp(-2 * numpy.pi ** 2 * ((x * across) ** 2 + (y * down) ** 2)), (high + 2 * over, wide + 2 * beside))
    return soft[over:over + high, beside:beside + wide]


def waves(at, seed, octaves, often):
    """A smooth line between -1 and 1 that never repeats, with finer waves on it."""
    chance, line, whole, much = numpy.random.default_rng(seed), numpy.zeros_like(at), 0, 1.0
    for _ in range(octaves):
        heights, x = chance.uniform(-1, 1, 4096), at * often + chance.uniform(0, 1000)
        n = numpy.floor(x).astype(int)
        t = x - n
        t = t * t * t * (t * (t * 6 - 15) + 10)
        line += much * (heights[n % 4096] * (1 - t) + heights[(n + 1) % 4096] * t)
        whole, much, often = whole + much, much / 2, often * 2
    return line / whole


def picture(values):
    """The JPEG original. Its fine grain keeps a soft sky free of steps, and the quality keeps the grain: docs/quality.md has the measures."""
    high, wide, _ = values.shape
    shown = numpy.clip(values, 0, 1) ** (1 / 2.2) * 255
    shown = shown + numpy.random.default_rng(1).normal(0, 1.15, (high, wide, 1)) + numpy.random.default_rng(2).uniform(-.5, .5, (high, wide, 3))
    return Image.fromarray(shown.round().clip(0, 255).astype("uint8"))
