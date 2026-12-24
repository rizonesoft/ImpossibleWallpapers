# Sizes and cuts

| File | Pixels | Shape | For |
| --- | --- | --- | --- |
| `wallpapers/<design>-<light or dark>.jpg` | 2560 x 1440 | 16:9 | The original; monitors |
| `web/<design>-<light or dark>-1920.jpg` | 1920 x 1080 | 16:9 | Full HD monitors |
| `web/<design>-<light or dark>-laptop.jpg` | 2304 x 1440 | 16:10 | Most laptops |
| `web/<design>-<light or dark>-tablet.jpg` | 1920 x 1440 | 4:3 | Tablets |
| `web/<design>-<light or dark>-640.jpg` | 640 x 360 | 16:9 | Previews, never a desktop |

## What is cut off?

The laptop and the tablet file keep the whole height and lose a part of the sides. Each design has a `focus` in [`manifest.json`](../manifest.json) that says which part stays, so the ribbon of Silk stays in the middle and the smoke of Vesper stays whole.

## Is there a larger one?

Not yet. Nothing here is enlarged: a picture is either drawn at a size or cut from a larger one. On a 4K monitor the original is shown at one and a half times its size.

## How are the cuts made?

```
python3 -m pip install -r requirements.txt
python3 tools/cuts.py --write
```

A cut is made again when its master, its size or its focus changes. `python3 tools/cuts.py` alone compares every file with the manifest, and runs on every push.
