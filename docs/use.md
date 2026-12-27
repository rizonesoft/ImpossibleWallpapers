# Use the wallpapers

Choose a design on [the website](https://wallpapers.impossibleos.co/): its page gives you the file that fits your screen first. Or take it from [`wallpapers/`](../wallpapers/) and [`web/`](../web/). Keep it in a folder that stays where it is, such as Pictures.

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

Take the file for your system: it stands on the page of each design on [the website](https://wallpapers.impossibleos.co/), under "Day and night in one". The picture then changes together with the light or dark appearance of the system. None of them needs an administrator.

### Windows 11

1. Right-click the ZIP, choose "Extract All", and open the folder that it makes.
2. Open `Use.cmd` with a double click. Windows may ask once whether to run a file from the internet.

A window says which design is your wallpaper. From now on the picture changes when you choose Light or Dark in Settings, Personalization, Colors, or when a program does that for you. Windows itself has no clock for it. [Auto Dark Mode](https://github.com/AutoDarkMode/Windows-Auto-Night-Mode), a free program of somebody else, is one.

**To another design:** do the same with its ZIP. **Back:** open `Remove.cmd`, or go to Settings, Apps, Installed apps, "Impossible Wallpapers", Uninstall, which works without the ZIP too. The wallpaper you had before comes back, and nothing stays.

What it does: it keeps the two pictures and itself in a folder of its own in `%LOCALAPPDATA%\Impossible Wallpapers`, and starts with Windows. A file that you put beside them stays, and one that you save over them goes with them. It waits until Windows tells it about a change, and holds about 100 MB of memory while it waits. When you choose another wallpaper yourself, that one stays and the program ends.

- **"Your background is a slide show, Spotlight or a picture for each screen":** those are more than one file, so they could not come back. Choose one picture in Settings, Personalization, Background first.
- **"Unpack the whole archive":** it was opened inside the ZIP, or a file is missing or damaged. Extract it again.
- **It stopped half way:** open `Use.cmd` again, or `Remove.cmd`. Both end well.
- **It stays light, or stays dark:** one of its two pictures is gone or held by another program. What is shown stays, and Windows tells you once. Open `Use.cmd` again.
- **You would rather type:** `powershell -ExecutionPolicy Bypass -File windows.ps1`, and `-Remove` at its end to go back.

**Only one light:** open `...-light.themepack` or `...-dark.themepack` in the same folder. It is an ordinary theme of Windows and also sets the colour. Save your own theme first, in Settings, Personalization, Themes, "Save", and choose it there again to go back.

### Mac

1. Put the `.heic` into your Pictures folder, and leave it there.
2. Open System Settings, Wallpaper, and press "Add Photo". On macOS 26 it is the first tile under "Your Photos".
3. Press "Choose..." (on macOS 26 "Choose File..."), and choose the file.
4. The desktop changes at once. When it does not, press the new picture in the list. The menu beside it says "Automatic": leave it so.

The picture changes with Light and Dark in System Settings, Appearance, where "Auto" follows the sun. **To another design:** add its file in the same way. **Back:** choose your earlier wallpaper in the same window, then delete the file.

Each release is tried on macOS 15 and on the newest macOS, with every design, before it is published.

### GNOME

GNOME 46 and newer, such as Ubuntu 24.04.

1. Open the ZIP in Files, which unpacks it into a folder.
2. In that folder, a right click on `Use.sh`, then "Run as a Program". A window says what it did. (A double click only opens the file to read.) Archives from before version 1.3.0 do not have `Use.sh`: type `sh gnome.sh` there, as below.

The background changes with the style in Settings, Appearance, and the design stands there in the list. **To another design:** do the same with its ZIP. **Back:** the same with `Remove.sh`. Both backgrounds from before come back, and nothing stays. **You would rather type:** `sh gnome.sh`, and `sh gnome.sh --remove`.

## How do I know that a file comes from here?

GitHub signs where each file of a release was built, from version 1.2.0 on. With [its program](https://cli.github.com/), in the folder of the file:

```
gh attestation verify impossible-wallpapers-lumen-windows-1.3.0.zip --repo rizonesoft/ImpossibleWallpapers --signer-workflow rizonesoft/ImpossibleWallpapers/.github/workflows/release.yml
```

It ends with "Verification succeeded" for a file with exactly the bytes that one of our releases made, whatever its name, and with an error for every other one.

## How does a program find them?

[`manifest.json`](../manifest.json) names the default, every design, and every file with its size and SHA-256. Name the commit you took, and compare the digests after a copy.

Whoever draws icons on a picture reads the colour for their names from `labels`: `labels.dark` of a design belongs to its picture for the night, and `labels.light` to the one for the day. `colour` is `#FFFFFF` or `#1B1B1B`, and `contrast` is the lowest contrast it has under icons at the left, in 17 views of a desktop: [how it is measured](quality.md#which-label-can-be-read-on-which-picture).

## What do I owe you?

A credit with a link to the pictures and to the licence. You may crop, colour and print them, also in something you sell; then say that you changed them.

```text
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), cropped, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
```
