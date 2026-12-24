<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="identity/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="identity/banner-light.png">
  <img alt="Impossible Wallpapers: five designs, each made twice: one for the day and one for the night. Below it a strip of the pictures." src="identity/banner-light.png" width="100%">
</picture>

# Impossible Wallpapers

**The desktop backgrounds of Impossible OS.**<br>Every design comes twice: once for the day and once for the night.

<!-- made:badges -->
[![Tests](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/tests.yml)
[![Site](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/pages.yml)
[![Drift](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/drift.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleWallpapers/actions/workflows/drift.yml)
[![Designs: 5](https://img.shields.io/badge/Designs-5-0078D4)](https://wallpapers.impossibleos.co/)
[![Pictures: 10](https://img.shields.io/badge/Pictures-10-0078D4)](https://wallpapers.impossibleos.co/)
[![Originals: 2560 x 1440](https://img.shields.io/badge/Originals-2560%20x%201440-0078D4)](docs/quality.md)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-blue)](LICENSE)
<!-- /made:badges -->

<!-- made:family -->
[Impossible OS](https://impossibleos.co/) · [Impossible SDK](https://sdk.impossibleos.co/) · [Impossible Brand](https://brand.impossibleos.co/) · [Impossible Icons](https://icons.impossibleos.co/) · [Impossible Cursors](https://cursors.impossibleos.co/) · [Impossible Sounds](https://sounds.impossibleos.co/) · [Impossible Fonts](https://fonts.impossibleos.co/) · [Impossible Iodine](https://iodine.impossibleos.co/) · [Screensavers](https://screensavers.impossibleos.co/)
<!-- /made:family -->

</div>

## Where can I try them?

**[wallpapers.impossibleos.co](https://wallpapers.impossibleos.co/)** puts them on a desktop with icons and a taskbar. Drag the line between day and night, see each design on a laptop, a tablet and a phone, and open it over your whole screen.

<a href="https://wallpapers.impossibleos.co/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/site-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/images/site-light.png">
  <img alt="The website: a desktop with icons and a window, half of it by day and half by night, and the five designs below it." src="docs/images/site-light.png" width="100%">
</picture></a>

## Which designs are there?

<!-- made:counts -->
**5 designs, 10 pictures.** Every original is 2560 x 1440 pixels. The default is Silk, dark.
<!-- /made:counts -->

<!-- made:designs -->
| Design | Day | Night |
| --- | --- | --- |
| **[Silk](https://wallpapers.impossibleos.co/#silk)**<br>Two ribbons of light that cross on a quiet field. | <img src="web/silk-light-640.jpg" width="320" alt="Silk, light"> | <img src="web/silk-dark-640.jpg" width="320" alt="Silk, dark"> |
| **[Vesper](https://wallpapers.impossibleos.co/#vesper)**<br>Smoke in pink and violet that rises on the right. | <img src="web/vesper-light-640.jpg" width="320" alt="Vesper, light"> | <img src="web/vesper-dark-640.jpg" width="320" alt="Vesper, dark"> |
| **[Tideglass](https://wallpapers.impossibleos.co/#tideglass)**<br>A wave of glass with light playing under it. | <img src="web/tideglass-light-640.jpg" width="320" alt="Tideglass, light"> | <img src="web/tideglass-dark-640.jpg" width="320" alt="Tideglass, dark"> |
| **[Faultline](https://wallpapers.impossibleos.co/#faultline)**<br>Stone, split by a vein of copper. | <img src="web/faultline-light-640.jpg" width="320" alt="Faultline, light"> | <img src="web/faultline-dark-640.jpg" width="320" alt="Faultline, dark"> |
| **[Strata](https://wallpapers.impossibleos.co/#strata)**<br>Hills of folded paper, one behind the other. | <img src="web/strata-light-640.jpg" width="320" alt="Strata, light"> | <img src="web/strata-dark-640.jpg" width="320" alt="Strata, dark"> |
<!-- /made:designs -->

## How do I use one?

1. Download the size of your screen on [the website](https://wallpapers.impossibleos.co/), or take the files from [`wallpapers/`](wallpapers/) and [`web/`](web/).
2. Set it: [the steps for Windows, Mac and Linux](docs/use.md).
3. A program reads [`manifest.json`](manifest.json): the default, every design and every file with its SHA-256.

## What makes them different?

- **Made in pairs.** Day and night share one composition, so a desktop that turns dark in the evening stays the same place.
- **Room for icons.** Every design is quiet on the left, where icons stand.
- **Never enlarged.** Each size is cut from the original around the part that matters.
- **The same everywhere.** Impossible OS, the websites and the banners of the family take these files, and [a check every six hours](docs/quality.md) finds one that differs.

## What is in this repository?

| Path | What it holds |
| --- | --- |
| [`wallpapers/`](wallpapers/) | The originals |
| [`web/`](web/) | The same pictures for Full HD, laptops, tablets and previews |
| [`manifest.json`](manifest.json) | The default, the designs and every file with its digest |
| [`tools/`](tools/) | The cuts, the website and the checks |
| [`identity/`](identity/) | Icon and banners, from [Impossible Brand](https://github.com/rizonesoft/ImpossibleBrand) |

What each project of the family takes from another, and whether it is up to date, stands on [the page of the family](https://sdk.impossibleos.co/docs/family.html).

## Licence

The pictures are under [CC BY 4.0](LICENSE): use them in any project, also a commercial one, and name Impossible Wallpapers. The code in `site/`, `tools/` and `tests/` is under [MIT](LICENSE-CODE). What came from elsewhere stands in [CREDITS.md](CREDITS.md).
