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

GNOME holds one picture for light and one for dark, which is what a pair is made for:

```
gsettings set org.gnome.desktop.background picture-uri "file://$HOME/Pictures/vesper-light.jpg"
gsettings set org.gnome.desktop.background picture-uri-dark "file://$HOME/Pictures/vesper-dark.jpg"
```

In KDE Plasma, right-click the desktop, choose "Configure Desktop and Wallpaper" and add the picture.

## How do I change it with the time of day?

GNOME does it with the two lines above when the appearance changes. Windows has no setting for it. A scheduled task that runs this in PowerShell at a time you choose sets a picture:

```
$path = "$env:USERPROFILE\Pictures\vesper-dark.jpg"
Add-Type -Name Desk -Namespace Wall -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern bool SystemParametersInfo(int a, int b, string c, int d);'
[Wall.Desk]::SystemParametersInfo(20, 0, $path, 3)
```

## How does a program find them?

[`manifest.json`](../manifest.json) names the default, every design, and every file with its size and SHA-256. Name the commit you took, and compare the digests after a copy.

Whoever draws icons on a picture reads the colour for their names from `labels`: `labels.dark` of a design belongs to its picture for the night, and `labels.light` to the one for the day. `colour` is `#FFFFFF` or `#1B1B1B`, and `contrast` is the lowest contrast it has under icons at the left, in 17 views of a desktop: [how it is measured](quality.md#which-label-can-be-read-on-which-picture).

## What do I owe you?

A credit with a link to the pictures and to the licence. You may crop, colour and print them, also in something you sell; then say that you changed them.

```text
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), cropped, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
```
