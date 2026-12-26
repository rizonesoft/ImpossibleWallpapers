<#
The ZIP for Windows, used as docs/use.md says, on the Windows of a workflow:

    powershell -ExecutionPolicy Bypass -File tests/windows_desktop.ps1 -Release build/release -Out build/seen

It changes the wallpaper and the colour of the computer it runs on, so it asks for GitHub's.
#>
param([Parameter(Mandatory)] [string] $Release, [Parameter(Mandatory)] [string] $Out)
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') { throw 'It changes the wallpaper of this computer, so it runs on the one of GitHub only.' }
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$root = Split-Path $PSScriptRoot
$version = (Get-Content (Join-Path $root 'family.json') -Raw | ConvertFrom-Json).version
$desktop, $colours = 'HKCU:\Control Panel\Desktop', 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
[void] (New-Item -ItemType Directory -Path $Out -Force)
$script:faults = 0

function Same($what, $got, $want) { if ("$got" -ceq "$want") { "  right: $what" } else { $script:faults++; "  WRONG: ${what}: has '$got', wanted '$want'" } }
function Small($image, $wide, $high) {     # 32 x 18, as a screen of this shape shows it
    $part = [Math]::Min($image.Width / $wide, $image.Height / $high)
    $cut = New-Object Drawing.RectangleF (($image.Width - $wide * $part) / 2), (($image.Height - $high * $part) / 2), ($wide * $part), ($high * $part)
    $small = New-Object Drawing.Bitmap 32, 18
    $on = [Drawing.Graphics]::FromImage($small); $on.InterpolationMode = 'HighQualityBicubic'
    $on.DrawImage($image, (New-Object Drawing.RectangleF 0, 0, 32, 18), $cut, 'Pixel'); $on.Dispose()
    , $small
}
function Shown($name, $design) {     # which picture of the design is behind the desktop, at the right, where no icon is
    (New-Object -ComObject Shell.Application).MinimizeAll(); Start-Sleep 2
    $area = [Windows.Forms.Screen]::PrimaryScreen.Bounds
    $seen = New-Object Drawing.Bitmap $area.Width, $area.Height
    $on = [Drawing.Graphics]::FromImage($seen); $on.CopyFromScreen(0, 0, 0, 0, $seen.Size); $on.Dispose()
    $seen.Save((Join-Path (Resolve-Path $Out) "$name.png")); $one = Small $seen $area.Width $area.Height
    $far = foreach ($mode in 'light', 'dark') {
        $whole = [Drawing.Image]::FromFile((Join-Path $root "wallpapers\$design-$mode.jpg")); $two = Small $whole $area.Width $area.Height; $whole.Dispose()
        $apart = foreach ($y in 1..12) { foreach ($x in 10..30) { $a, $b = $one.GetPixel($x, $y), $two.GetPixel($x, $y); [Math]::Abs($a.R - $b.R) + [Math]::Abs($a.G - $b.G) + [Math]::Abs($a.B - $b.B) } }
        ($apart | Sort-Object)[126] / 3     # the middle one of 252: a message of the system over a part of the desktop does not count
    }
    if ([Math]::Min($far[0], $far[1]) -ge 12) { "neither $far" } elseif ($far[0] -lt $far[1]) { 'light' } else { 'dark' }
}
function Until([string] $name, [string] $design, [string] $want) { for ($turn = 0; $turn -lt 10; $turn++) { $got = Shown $name $design; if ($got -eq $want) { break } }; $got }
function Now { (Get-ItemProperty $desktop).WallPaper, (Get-ItemProperty $desktop).WallpaperStyle, (Get-ItemProperty $desktop).TileWallpaper -join ' | ' }
function Runs { @(Get-CimInstance Win32_Process -Filter "name='powershell.exe'" | Where-Object CommandLine -Match '-Watch').Count }

$packs = foreach ($design in 'lumen', 'silk') { $to = Join-Path $env:TEMP $design; Expand-Archive -LiteralPath (Join-Path $Release "impossible-wallpapers-$design-windows-$version.zip") -DestinationPath $to -Force; $to }
$before = Now; "before: $before"
"$([Environment]::OSVersion.VersionString), PowerShell $($PSVersionTable.PSVersion)"

'Both, changed with the colour'
Set-ItemProperty $colours AppsUseLightTheme 1
powershell -ExecutionPolicy Bypass -File (Join-Path $packs[0] 'windows.ps1'); Same 'it ends well' $LASTEXITCODE 0
Same 'light' (Until 'light' 'lumen' 'light') 'light'
Set-ItemProperty $colours AppsUseLightTheme 0; Same 'dark, by itself' (Until 'dark' 'lumen' 'dark') 'dark'
Set-ItemProperty $colours AppsUseLightTheme 1; Same 'light again' (Until 'again' 'lumen' 'light') 'light'
Same 'one program runs' (Runs) 1

'The next sign-in'
Get-CimInstance Win32_Process -Filter "name='powershell.exe'" | Where-Object CommandLine -Match '-Watch' | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Set-ItemProperty $colours AppsUseLightTheme 0; Start-Sleep 3
$line = (Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run').'Impossible Wallpapers'
$program, $words = $line -split ' ', 2; Start-Process $program $words     # as Windows does it
Same 'a colour that changed meanwhile is caught up' (Until 'sign-in' 'lumen' 'dark') 'dark'

'Another design, and back'
powershell -ExecutionPolicy Bypass -File (Join-Path $packs[1] 'windows.ps1'); Same 'dark' (Until 'silk' 'silk' 'dark') 'dark'
Same 'one program runs' (Runs) 1
powershell -ExecutionPolicy Bypass -File (Join-Path $packs[1] 'windows.ps1') -Remove
Same 'the wallpaper from before' (Now) $before
Same 'no program' (Runs) 0
Same 'no folder' (Test-Path (Join-Path $env:LOCALAPPDATA 'Impossible Wallpapers')) $false

'A theme pack for one light'
foreach ($mode in 'dark', 'light') {
    Start-Process (Join-Path $packs[0] "lumen-$mode.themepack")
    for ($turn = 0; $turn -lt 30 -and (Now) -notmatch "lumen-$mode"; $turn++) { Start-Sleep 1 }
    Start-Sleep 3; Get-Process SystemSettings -ErrorAction SilentlyContinue | Stop-Process -Force
    Same "$mode picture" (Until "theme-$mode" 'lumen' $mode) $mode
    $said = Get-ItemProperty $colours; Same "$mode colour" "$($said.AppsUseLightTheme) $($said.SystemUsesLightTheme)" $(if ($mode -eq 'light') { '1 1' } else { '0 0' })
}
"$($script:faults) faults"
exit [Math]::Min($script:faults, 1)
