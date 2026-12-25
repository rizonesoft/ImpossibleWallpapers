# What a wallpaper has to pass

| What | Has to be |
| --- | --- |
| Original | 2560 x 1440 or larger, JPEG, no turned or tagged picture |
| Pair | The same composition for the day and for the night |
| Surface | No seam, no 8-pixel blocks, no steps in a soft gradient, seen at full size |
| Edge | Nothing cut off that looks like a mistake |
| Cut | Laptop, tablet and phone keep the part that makes the design |
| Labels | A quiet region at the left, where icons stand: one colour of label reaches 4.5:1 in every view |
| Origin | Made for Impossible OS; no photograph or picture of anybody else |

`python3 tools/cuts.py` decodes every picture, compares it with [`manifest.json`](../manifest.json) and makes every cut again from its original. `python3 tools/views.py --check` measures the labels and the surface. A person looks at each original at full size, for its edge and for what no measure finds.

## Which label can be read on which picture?

[`manifest.json`](../manifest.json) names it in `labels`, by design and light: white `#FFFFFF` or dark `#1B1B1B`, without a shadow. The worst pixel in the cells of the first five icons at the left decides. A cell is 96 pixels wide and 84 high, the first begins 8 from the corner and the others stand below it, and on a screen of 3840 x 2160 all is twice as large. The whole cell counts, so a label can be read wherever in it the letters stand.

<!-- made:labels -->
| Picture | Label | Lowest contrast |
| --- | --- | --- |
| Silk, day | `#1B1B1B` | 11.2:1 |
| Silk, night | `#FFFFFF` | 17.0:1 |
| Vesper, day | `#1B1B1B` | 12.8:1 |
| Vesper, night | `#FFFFFF` | 18.8:1 |
| Tideglass, day | `#1B1B1B` | 11.5:1 |
| Tideglass, night | `#FFFFFF` | 16.8:1 |
| Faultline, day | `#1B1B1B` | 5.6:1 |
| Faultline, night | `#FFFFFF` | 11.1:1 |
| Strata, day | `#1B1B1B` | 15.1:1 |
| Strata, night | `#FFFFFF` | 18.1:1 |
<!-- /made:labels -->

Each picture is laid on a desktop in 17 views: whole, at Full HD, and filled, stretched, fitted, centred and tiled at 1024 x 768, 1920 x 1080 and 3840 x 2160. `python3 tools/views.py --out build/views` draws them into a new folder. They are scaled as Impossible OS does it: with the box filter when stretched or fitted, and bilinear at Full HD and when filled. Two things are not measured: the ground beside a picture that does not fill the screen, because the desktop chooses its colour, and icons at the right, where the designs have their shapes. A desktop with icons there puts a ground behind the labels.

## How is the surface measured?

| Fault | Measure | Limit | The first ten | Spoilt on purpose |
| --- | --- | --- | --- | --- |
| Blocks | Jumps on the 8-pixel grid against all others | 1.8 | 1.54 at most | 1.96 at least, saved at quality 30 |
| Seam | The middle jump along a whole row or column | 3.5 | 3 at most | 4, one half made 4 levels darker |
| Steps | Level, a jump of 4 to 16, level, in percent | 0.006 | 0.0034 at most | 0.011 at least, cut to 32 levels and saved again |

Faultline is grain everywhere. A seam of 4 levels hides in it, and so do steps once the picture is saved, from the measure and from the eye.

A fault is named with its place: the picture, the view, the icon and the pixel for a label, the column or the row for a seam, and the first pixel for steps. `python3 tools/views.py --surface wallpapers/silk-dark.jpg` looks at one file.

## What did the first look find?

All five pairs were looked at in December 2026 in seven views each: whole, Full HD, filled, stretched, fitted, centred and tiled. No seam, block or step was visible. That look had the icons at the right, with white labels and a shadow: they are readable there on Silk by night in every view, and on no day picture. So a desktop needs dark labels, or a ground behind them, on a day picture.
