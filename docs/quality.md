# What a wallpaper has to pass

| What | Has to be |
| --- | --- |
| Original | 2560 x 1440 or larger, 16:9, both lights the same size, JPEG, no turned or tagged picture |
| Tall original | 1440 x 3120, both lights, a composition of its own, its main shape whole, a clock of 3:1 |
| Pair | The same composition for the day and for the night |
| Surface | No seam, no 8-pixel blocks, no steps in a soft gradient, seen at full size |
| Edge | Nothing cut off that looks like a mistake |
| Cut | Laptop, tablet and phone keep the part that makes the design |
| Labels | A quiet region at the left, where icons stand: one colour of label reaches 4.5:1 in every view |
| Origin | Made for Impossible OS; no photograph or picture of anybody else |

The originals of Vesper, Tideglass and Faultline were enlarged from 1672 x 941 before they came here, so they are softer at full size than 2560 x 1440 could be: [was anything enlarged?](sizes.md#was-anything-enlarged)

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
| Aurora, day | `#1B1B1B` | 11.2:1 |
| Aurora, night | `#FFFFFF` | 17.0:1 |
| Origami, day | `#1B1B1B` | 14.5:1 |
| Origami, night | `#FFFFFF` | 15.2:1 |
| Lumen, day | `#1B1B1B` | 13.5:1 |
| Lumen, night | `#FFFFFF` | 13.5:1 |
<!-- /made:labels -->

Each picture is laid on a desktop in 17 views: whole, at Full HD, and filled, stretched, fitted, centred and tiled at 1024 x 768, 1920 x 1080 and 3840 x 2160. `python3 tools/views.py --out build/views` draws them into a new folder. It works in `build/.staging`, which is its own and is emptied by each run, and `build/` has to be a plain folder on the same disk. They are scaled as Impossible OS does it: with the box filter when stretched or fitted, and bilinear at Full HD and when filled. Two things are not measured: the ground beside a picture that does not fill the screen, because the desktop chooses its colour, and icons at the right, where the designs have their shapes. A desktop with icons there puts a ground behind the labels.

## Can the clock be read on a phone?

A tall picture is filled, its middle kept, on phones of 1170 x 2532, 1080 x 2400 and 1080 x 1920. On a locked phone the clock and the date stand between 10 and 90 percent of the width and 8 and 28 percent of the height. One colour, white `#FFFFFF` or dark `#1B1B1B`, has to reach 3:1 at the worst pixel there on all three: the limit of WCAG 2.2 for large letters. A phone chooses the colour itself, so it stands in no file. `python3 tools/views.py --check` measures it, and with `--faults` the worst place is cut out.

## How is the surface measured?

| Fault | Measure | Limit | The first ten | Spoilt on purpose |
| --- | --- | --- | --- | --- |
| Blocks | Jumps on the 8-pixel grid against all others | 1.8 | 1.54 at most | 1.96 at least, saved at quality 30 |
| Seam | The middle jump along a whole row or column | 3.5 | 3 at most | 4, one half made 4 levels darker |
| Steps | Level, a jump of 4 to 16, level, in percent | 0.006 | 0.0034 at most | 0.011 at least, cut to 32 levels |

Faultline is grain everywhere. A seam of 4 levels hides in it, and so do steps once the picture is saved, from the measure and from the eye.

A fault is named with its place: the picture, the view, the icon and the pixel for a label, the column or the row for a seam, and the first pixel for steps. `python3 tools/views.py --surface wallpapers/silk-dark.jpg` looks at one file. With `--faults build/faults`, `--check`, `--surface` and `--same` also cut out each place, 256 pixels wide and high, into that new folder; the name of a file says the picture, the view, the fault and the pixel.

## Is a new original still the same picture?

`python3 tools/views.py --same v1.0.0` compares each original with the one of that commit; without a commit it takes the last one. The new one is scaled to the old size, and the worst square of 16 pixels decides. A file that was only enlarged is 1 to 4 levels of 255 away, one with a part moved by 8 pixels 42 at least, and the limit is 12. For a larger original it also says how much detail stands there that the old size cannot hold, as a multiple of what an enlarged file has; below 1.25 it says that there is no more. A design that the commit does not have is named and passes, and one that is gone since is a fault. Each command ends with 0 when all is well, 1 for a fault and 2 when it cannot measure.

## What did the first look find?

All five pairs were looked at in December 2026 in seven views each: whole, Full HD, filled, stretched, fitted, centred and tiled. No seam, block or step was visible. That look had the icons at the right, with white labels and a shadow: they are readable there on Silk by night in every view, and on no day picture. So a desktop needs dark labels, or a ground behind them, on a day picture.

## What did the look at Aurora find?

Looked at on 25 December 2026, by day and by night, at full size, in all 17 views and on the three phones. No seam, block or step was visible, and the ribbon stays whole in every cut and on every phone. Tiled, or centred on a small screen, a 4K original shows only its upper left or its middle: there the desktop has sky. A cut of a 4K original is saved finer than the others, because the grain that hides the squares of a JPEG gets lost on the way down.

## What did the look at Origami find?

Looked at on 25 December 2026, by day and by night, at full size, in all 17 views, on the three phones, and on the desktop of the website with its icons and its open window. No seam, block or step was visible. The first night was the day in dark, so it was drawn again with its lamp at the other side. The place where the folds meet stays in every cut and on every phone. The labels stand on one plane without a fold. Centred on a small screen or tiled, a 4K original shows little more than that plane: there the desktop is plain paper.

## What did the look at Lumen find?

Looked at on 26 December 2026, by day and by night, at full size, in all 17 views, on the three phones, and on the desktop of the website with its icons and its open window. No seam, block or step was visible. In the first drawing the wall met the floor in a hard line, which the measure named; now one goes over into the other. The four ribbons can be told apart at each crossing, also on the smallest phone, and the floor gives the light back by day and by night. The logo stays whole in every cut and on every phone, and at night it glows without glaring. The labels stand on the bare wall. A 4K original that is centred on a small screen shows a part of the logo, and a tiled one shows the wall.
