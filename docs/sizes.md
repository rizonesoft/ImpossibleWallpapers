# Sizes and cuts

| File | Pixels | Shape | For |
| --- | --- | --- | --- |
| `wallpapers/<design>-<light or dark>.jpg` | 2560 x 1440 or larger | 16:9 | The original; monitors |
| `wallpapers/phone/<design>-<light or dark>.jpg` | 1440 x 3120 | 19.5:9 | Phones, for a design that has them |
| `web/<design>-<light or dark>-2560.jpg` | 2560 x 1440 | 16:9 | Monitors, when the original is larger |
| `web/<design>-<light or dark>-1920.jpg` | 1920 x 1080 | 16:9 | Full HD monitors |
| `web/<design>-<light or dark>-laptop.jpg` | 2304 x 1440 | 16:10 | Most laptops |
| `web/<design>-<light or dark>-tablet.jpg` | 1920 x 1440 | 4:3 | Tablets |
| `web/<design>-<light or dark>-640.jpg` | 640 x 360 | 16:9 | Previews, never a desktop |

## What is cut off?

The laptop and the tablet file keep the whole height and lose a part of the sides. Each design has a `focus` in [`manifest.json`](../manifest.json) that says which part stays, so the ribbon of Silk stays in the middle and the smoke of Vesper stays whole.

## Is there one for phones?

A phone shows a quarter of a wide picture, so a design can have a tall one, drawn for that shape and not cut from the wide one. `"phone": true` in [`manifest.json`](../manifest.json) says that it does, and in an archive its name ends in `-phone.jpg`. Aurora, Origami and Lumen have them. For any other design take the tablet file; a phone shows its middle.

## Is there a larger one?

Aurora, Origami and Lumen have 3840 x 2160, the size of a 4K monitor, and were drawn at that size. The first five have 2560 x 1440, which such a monitor shows at one and a half times its size. [`manifest.json`](../manifest.json) has the `size` of every file.

## Was anything enlarged?

Three designs, before they came here: Vesper, Tideglass and Faultline were made at 1672 x 941 and enlarged to 2560 x 1440 on 12 December 2026. Of Silk and Strata only the files at 2560 x 1440 are known. The cuts are never enlarged: each is as large as the part of the original it shows, or smaller.

## Can a picture be drawn again?

Aurora, Origami and Lumen can. `python3 tools/drawing.py aurora --out build/aurora` draws the four originals of Aurora into a new folder, and `origami` or `lumen` in its place draws the others. [`tools/draw/`](../tools/draw) has one program for each design, which says how. Of the first five only the pictures were kept.

## How are the cuts made?

```
python3 -m pip install -r requirements.txt
python3 tools/cuts.py --write
```

A cut is made again when its master, its size or its focus changes. `python3 tools/cuts.py` alone compares every file with the manifest, and runs on every push.
