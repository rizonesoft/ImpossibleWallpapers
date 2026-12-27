# What changed

A picture that is replaced, added or taken away gets a line here. Each version is [a release](https://github.com/rizonesoft/ImpossibleWallpapers/releases) with its archives and checksums.

## 1.3.0 (2026-12-27)

Every design has its own page, and on GNOME nobody has to type any more. No picture changed, and the files for Windows and Mac work as before.

- **A page for each design,** such as [Lumen](https://wallpapers.impossibleos.co/lumen/): the design in a monitor by day and by night, the file that fits your screen first, and both originals in one ZIP. The arrow keys lead to the next design. A design with a tall picture is shown on three phones, with a clock.
- **GNOME:** the ZIP has `Use.sh` and `Remove.sh`. In Files, a right click and "Run as a Program" sets the design or takes it away.
- **GNOME:** a background that you choose while a design is being set, or taken away, stays. And a disk that becomes full on the way leaves your background as it was, also on a new account.

[How do I use them?](https://wallpapers.impossibleos.co/docs/use/#how-do-i-change-it-with-the-time-of-day)

## 1.2.3 (2026-12-27)

A repair for GNOME and Windows. No picture changed, and the files for Mac work as before.

- **GNOME:** when the disk becomes full in the middle of a change, both backgrounds from before stay. Until now the light one could be new and the dark one old.
- **Windows 11:** a wallpaper of your own, in a folder that also has a `light.jpg` or a `dark.jpg`, stays in every moment when you choose it. When one of the two pictures of a design is gone, Windows now tells you so once.

[How do I use them?](https://wallpapers.impossibleos.co/docs/use/#how-do-i-change-it-with-the-time-of-day)

## 1.2.1 (2026-12-26)

A repair for Windows. No picture changed, and the files for Mac work as before.

- **Windows 11:** 1.2.0 copied its own program straight to its final name. When Windows was switched off in the middle of a change to another design, half a program was left, and "Uninstall" in Settings said that all was well and did nothing. The program is now there whole or not at all. If this happened to you, open `Remove.cmd` in the folder of any ZIP. And when one of its two pictures is gone or held by another program, what is shown stays, and a wallpaper that you choose while it changes its own is not written over.
- **GNOME:** a disk that is too full for the settings is noticed before the old pictures are deleted, and `--remove` says so when the file of your old background is gone.
- **Mac:** the guide says where to press on macOS 15 and on macOS 26, and each release is tried in exactly that way.

[How do I use them?](https://wallpapers.impossibleos.co/docs/use/#how-do-i-change-it-with-the-time-of-day)

## 1.2.0 (2026-12-26)

Each design now comes as one file for your system, and the picture changes with the light or dark appearance. No picture changed.

- **Windows 11:** a ZIP to open with a double click. A small program waits for the change, and Settings, Apps takes it away again and brings your old wallpaper back, and a theme for each light.
- **Mac:** one `.heic` with both pictures.
- **GNOME:** a ZIP that puts the design into the list of Settings, for the light and the dark style.
- GitHub signs where each file of a release was built, and `gh attestation verify` checks it.

[How do I use them?](https://wallpapers.impossibleos.co/docs/use/#how-do-i-change-it-with-the-time-of-day)

## 1.1.0 (2026-12-26)

Three new designs, the first at 4K and the first with pictures made for phones. The first five are unchanged, byte for byte.

- **Aurora:** a ribbon of northern light over low hills.
- **Origami:** one sheet of paper in large quiet folds.
- **Lumen:** the impossible logo, made of light.
- Each of the three has its two originals at 3840 x 2160 and two tall pictures for phones at 1440 x 3120. In an archive the tall ones end in `-phone.jpg`.
- Their archives also have a cut at 2560 x 1440, beside the sizes that every design has.
- `python3 tools/drawing.py aurora --out build/aurora` draws the originals again; `origami` and `lumen` work in the same way.

[Which one has which size?](https://wallpapers.impossibleos.co/docs/sizes/)

## 1.0.0 (2026-12-24)

The first five designs, each for the day and for the night: Silk, Vesper, Tideglass, Faultline and Strata.

- `impossible-wallpapers-1.0.0.zip` has the ten originals at 2560 x 1440.
- An archive for each design has its two originals and every size cut from them: 1920 x 1080, 2304 x 1440, 1920 x 1440 and 640 x 360.
- `SHA256SUMS` proves a download: `sha256sum -c --ignore-missing SHA256SUMS`.

[How to set them on Windows, Mac and Linux](https://wallpapers.impossibleos.co/docs/use/).
