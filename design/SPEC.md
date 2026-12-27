# What the page and the pictures have to be

## The page

| Part | What it does |
| --- | --- |
| Family header | The name, the links of this website, light and dark, the same on all family websites |
| Desktop | The chosen design under real icons, a window and a taskbar, in a monitor; a line divides day and night and is dragged, or moved with the arrow keys |
| Designs | One tile for each, day and night in one picture; a press changes the desktop, the screens and the download |
| Controls | Show the desktop, full screen, download |
| On every screen | The same design on a monitor, a laptop, a tablet and a phone, each with the part that is kept; the phone shows the tall picture of a design that has one, and offers it |
| All designs | A card for each, day and night in one picture, with its name and line; it leads to the page of the design |
| Family footer | Every other website of the family |

- A reload, and the way back from a design, keep what was chosen. `/#vesper` and `/#try-vesper`, which were addresses once, lead to the downloads and to the desktop of `/vesper/`.
- The old pictures stay until the new ones can be drawn, so nothing flashes.
- Widths: 390 and 1280 pixels are drawn on purpose; everything between flows. Light and dark both.
- Every control works by keyboard and by touch, and has a name for a screen reader. Without scripts all pictures and downloads are there.
- Colours and type come from the site kit in `tools/common/site/`.

## The page of a design

`/vesper/` shows one design whole and gives it for the device at hand. In this order:

| Part | What it does | 1280 pixels | 390 pixels |
| --- | --- | --- | --- |
| Head | The name, its line, and the design before and after it | One row, the two at the right | The two in a row below |
| Desktop | The monitor of the first page, with the line, the icons and the full screen | Whole width | Whole width |
| Take it | The file that fits this screen, by day and by night, with its size; one ZIP with both originals | Left half | Below the desktop |
| About | What the design is, and its colours | Right half | Below "Take it" |
| On a phone | Three phones, each half day and half night, and a button that shows the clock | Words left, phones right | Phones below the words |
| Every file | A row for each size, and one file for each system that changes with the day | Two columns | One column |

- It has its own title, description and shared picture, and stands in the sitemap.
- The file that fits is one that covers the screen, of the nearest shape, and of those the smallest, with its size in pixels and MB. A screen that stands upright gets the tall picture where there is one. Where none covers the screen it is the one that is enlarged least, and a sentence says so. Where the screen is not known it is the original. All others stay in the list.
- A picture that does not load is said under the desktop, with a button that tries again.
- The arrow keys lead to the design before and after, round the whole list, while nothing is in focus that needs them. Back goes step by step.
- Only a design with tall pictures has phones. The clock stands in the place that `tools/views.py` measures, in the colour that is read better there.
- Without scripts the originals stand first, all files and both neighbours are there, and nothing is offered that cannot work.

## The pictures

[What a wallpaper has to pass](../docs/quality.md) holds the rules. A design is one idea, in one composition, in two lights, with a quiet region where icons stand. Nothing is enlarged, and nothing is taken from anybody else.
