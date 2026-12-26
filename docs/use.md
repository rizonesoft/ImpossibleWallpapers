# Use the wallpapers

Download a picture on [the website](https://wallpapers.impossibleos.co/), or take it from [`wallpapers/`](../wallpapers/) and [`web/`](../web/). Keep it in a folder that stays where it is, such as Pictures.

## How do I check a download?

A release has a file `SHA256SUMS` beside its archives. Put it into the folder of the archive, here Downloads, and run one of these. Each archive that is there gets a line, and `OK` says that it is what was published.

Windows, in PowerShell:

```
cd ~\Downloads
Get-Content SHA256SUMS | ForEach-Object { $sum, $name = $_ -split '  '; if (Test-Path $name) { if ((Get-FileHash $name).Hash -eq $sum) { "${name}: OK" } else { "${name}: FAILED" } } }
```

Mac, in Terminal:

```
cd ~/Downloads
shasum -a 256 -c --ignore-missing SHA256SUMS
```

Linux:

```
cd ~/Downloads
sha256sum -c --ignore-missing SHA256SUMS
```

`FAILED` mostly means a download that broke off, or a `SHA256SUMS` of another version: take both files again from [the same release](https://github.com/rizonesoft/ImpossibleWallpapers/releases). When it still says so, do not open the archive, and [tell us](https://github.com/rizonesoft/ImpossibleWallpapers/issues).

## How do I set one in Windows 11?

1. Right-click the picture and choose "Set as desktop background".
2. Open Settings, Personalization, Background, and choose Fill under "Choose a fit for your desktop image".

## How do I set one on a Mac?

1. Open System Settings, Wallpaper.
2. Press "Add Photo" and choose the picture.
3. Choose "Fill Screen".

## How do I set one on Linux?

In GNOME, open Settings, Appearance, press "Add Picture" and choose it. GNOME can hold one picture for light and one for dark: [use the file for GNOME](#how-do-i-change-it-with-the-time-of-day).

In KDE Plasma, right-click the desktop, choose "Configure Desktop and Wallpaper" and add the picture.

## How do I change it with the time of day?

Take the file for your system: it stands beside each design on [the website](https://wallpapers.impossibleos.co/), under "Day and night in one". The picture then changes together with the light or dark appearance of the system. None of them needs an administrator.

### Windows 11

1. Open the ZIP, press "Extract all", and open the folder `impossible-wallpapers-...` that it made.
2. Right-click an empty place in the folder, choose "Open in Terminal", and run:

```
powershell -ExecutionPolicy Bypass -File windows.ps1
```

It says which design is your wallpaper. From now on the picture changes when you choose Light or Dark in Settings, Personalization, Colors, or when a program does that for you. Windows itself has no clock for it.

**To another design:** do the same with its ZIP. **Back:** run the line again with `-Remove` at its end. The wallpaper you had before comes back, and nothing stays.

What it does: it keeps the two pictures and itself in `%LOCALAPPDATA%\Impossible Wallpapers`, and starts with Windows. It waits until Windows tells it about a change, and holds about 100 MB of memory while it waits. When you choose another wallpaper yourself, that one stays.

- **"Your background is a slide show, Spotlight or a picture for each screen":** those are not one file, so they could not come back. Choose one picture first, or add `-Force`.
- **"Unpack the whole archive first":** the terminal is in the ZIP and not in the folder that "Extract all" made.
- **It stopped half way:** run it again, or run it with `-Remove`. Both end well.

**Only one light:** open `...-light.themepack` or `...-dark.themepack` in the same folder. It is an ordinary theme of Windows and also sets the colour. Save your own theme first, in Settings, Personalization, Themes, "Save", and choose it there again to go back.

### Mac

1. Put the `.heic` into your Pictures folder, and leave it there.
2. Open System Settings, Wallpaper, press "Add Photo", and choose it.
3. If a menu beside the picture offers "Automatic", choose that.

The picture changes with Light and Dark in System Settings, Appearance, where "Auto" follows the sun. **Back:** choose your earlier wallpaper in the same window, then delete the file.

We tried it on macOS 26, which changes the picture without step 3. On macOS 15 we saw that it reads both pictures, and that a program cannot choose "Automatic" for you, also not for a picture of Apple; the menu itself we have not tried.

### GNOME

GNOME 46 and newer, such as Ubuntu 24.04. Unpack the ZIP, open a terminal in its folder, and run:

```
sh gnome.sh
```

The background changes with the style in Settings, Appearance, and the design stands there in the list. **To another design:** do the same with its ZIP, or choose it in the list. **Back:** `sh gnome.sh --remove`. Both backgrounds from before come back, and nothing stays.

## How do I know that a file comes from here?

GitHub signs where each file of a release was built, from version 1.2.0 on. With [its program](https://cli.github.com/), in the folder of the file:

```
gh attestation verify impossible-wallpapers-lumen-windows-1.2.0.zip --repo rizonesoft/ImpossibleWallpapers
```

It ends with "Verification succeeded" for a file that our release made, and with an error for every other one.

## How does a program find them?

[`manifest.json`](../manifest.json) names the default, every design, and every file with its size and SHA-256. Name the commit you took, and compare the digests after a copy.

Whoever draws icons on a picture reads the colour for their names from `labels`: `labels.dark` of a design belongs to its picture for the night, and `labels.light` to the one for the day. `colour` is `#FFFFFF` or `#1B1B1B`, and `contrast` is the lowest contrast it has under icons at the left, in 17 views of a desktop: [how it is measured](quality.md#which-label-can-be-read-on-which-picture).

## What do I owe you?

A credit with a link to the pictures and to the licence. You may crop, colour and print them, also in something you sell; then say that you changed them.

```text
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), cropped, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
```
