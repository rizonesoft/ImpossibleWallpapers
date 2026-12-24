# What a wallpaper has to pass

| What | Has to be |
| --- | --- |
| Original | 2560 x 1440 or larger, JPEG, no turned or tagged picture |
| Pair | The same composition for the day and for the night |
| Surface | No seam, no 8-pixel blocks, no steps in a soft gradient, seen at full size |
| Edge | Nothing cut off that looks like a mistake |
| Cut | Laptop, tablet and phone keep the part that makes the design |
| Labels | A quiet region at the left, where icons stand |
| Origin | Made for Impossible OS; no photograph or picture of anybody else |

`python3 tools/cuts.py` decodes every picture, compares it with [`manifest.json`](../manifest.json) and every cut with its part of the original. The surface, the edge and the quiet region are looked at by a person at full size.

## What did the first look find?

All five pairs were looked at in December 2026 in seven views each: whole, Full HD, filled, stretched, fitted, centred and tiled. No seam, block or step was visible. White labels with a shadow are readable on Silk by night in every view, and on no day picture. So a desktop needs dark labels, or a ground behind them, on a day picture.
