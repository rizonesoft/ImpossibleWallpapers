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
    [Windows.Forms.SendKeys]::SendWait('{ESC}')     # the Start menu, which a new Windows 11 opens by itself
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

function Colour($light) { Set-ItemProperty $colours AppsUseLightTheme $light }
function Watcher { Get-CimInstance Win32_Process -Filter "name='powershell.exe'" | Where-Object CommandLine -Match '-Watch' }
function Open($file) { cmd /c "`"$file`" < nul" | ForEach-Object { "    $_" } }     # as a double click does, and a key for the pause
function Wait-For([scriptblock] $true_, $seconds) { for ($turn = 0; $turn -lt $seconds -and -not (& $true_); $turn++) { Start-Sleep 1 }; [bool] (& $true_) }

$designs = (Get-Content (Join-Path $root 'manifest.json') -Raw | ConvertFrom-Json).pairs.id
$pack = @{}
foreach ($design in $designs) { $pack[$design] = Join-Path $env:TEMP "packs\$design"; Expand-Archive -LiteralPath (Join-Path $Release "impossible-wallpapers-$design-windows-$version.zip") -DestinationPath $pack[$design] -Force }
$run = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
if (Get-Process WWAHost, WebExperienceHostApp, UserOOBEBroker -ErrorAction SilentlyContinue) {     # Windows 11 asks a new person about privacy, over the whole screen
    [void] (New-Item 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\OOBE' -Force); Set-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\OOBE' DisablePrivacyExperience 1 -Type DWord
    Get-Process WWAHost, WebExperienceHostApp, UserOOBEBroker -ErrorAction SilentlyContinue | Stop-Process -Force
    if (-not (Wait-For { Get-Process explorer -ErrorAction SilentlyContinue } 15)) { Start-Process explorer.exe }
    Start-Sleep 10
}
$before = Now; "before: $before"
"$([Environment]::OSVersion.VersionString), $((Get-CimInstance Win32_OperatingSystem).Caption), PowerShell $($PSVersionTable.PSVersion)"

Add-Type -Namespace Test -Name Desktop -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern bool SystemParametersInfo(int action, int number, string path, int how);'
if ($before -match 'DesktopSpotlight') {
    'A new Windows 11, which shows Spotlight'
    Open (Join-Path $pack.lumen 'Use.cmd')
    Same 'it is refused, and stays' (Now) $before
    [void] [Test.Desktop]::SystemParametersInfo(20, 0, "$env:SystemRoot\Web\Wallpaper\Windows\img0.jpg", 3); $before = Now     # one picture is chosen, as the refusal says
}

'Each design, changed with the colour'
foreach ($design in $designs) {
    Colour 1
    Open (Join-Path $pack[$design] 'Use.cmd')
    Same "$design, light" (Until "$design-light" $design 'light') 'light'
    Colour 0; Same "$design, dark by itself" (Until "$design-dark" $design 'dark') 'dark'
    Colour 1; Same "$design, and light again" (Until "$design-again" $design 'light') 'light'
}
Same 'one program runs' @(Watcher).Count 1

'The next sign-in: Windows starts what it has in its list'
Watcher | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Colour 0; Start-Sleep 3
Same 'nothing runs' @(Watcher).Count 0
foreach ($mark in 'RunStuffHasBeenRun', 'StartupHasBeenRun') { Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\SessionInfo\$((Get-Process -Id $PID).SessionId)\$mark" -ErrorAction SilentlyContinue }     # as in a new session
Get-Process explorer | Stop-Process -Force     # and Explorer, which starts again, goes through the list
if (-not (Wait-For { Get-Process explorer -ErrorAction SilentlyContinue } 15)) { Start-Process explorer.exe }
Same 'Windows started it' (Wait-For { @(Watcher).Count -eq 1 } 120) $true
Same 'a colour that changed meanwhile is caught up' (Until 'sign-in' $design 'dark') 'dark'

'A picture that is gone'
function Read-Messages {     # what stands in the list of messages of Windows. On the computers of GitHub it is all that is to be seen: they do not want to be disturbed.
    foreach ($file in Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Notifications\wpndatabase.db*')) {
        $open = New-Object IO.StreamReader ([IO.File]::Open($file.FullName, 'Open', 'Read', 'ReadWrite, Delete')); try { $open.ReadToEnd() } catch [IO.IOException] { } finally { $open.Dispose() }
    }
}
Same 'nothing is said yet' ([bool] ((Read-Messages) -match 'cannot be shown')) $false
$light = (Get-ItemProperty $desktop).WallPaper -replace 'dark\.jpg$', 'light.jpg'; $away = $light -replace 'light\.jpg$', 'away.jpg'
Rename-Item -LiteralPath $light -NewName 'away.jpg'; Colour 1
Same 'Windows says so' (Wait-For { (Read-Messages) -match 'The picture light.jpg cannot be shown' } 30) $true
Same 'and what is shown stays' (Until 'gone' $design 'dark') 'dark'
Rename-Item -LiteralPath $away -NewName 'light.jpg'; Colour 0; Start-Sleep 2; Colour 1
Same 'and it changes when the picture is there again' (Until 'gone-back' $design 'light') 'light'
Colour 0; Start-Sleep 3

'Another wallpaper, chosen by the person'
$mine = Join-Path $root 'wallpapers\silk-light.jpg'
[void] [Test.Desktop]::SystemParametersInfo(20, 0, $mine, 3)
Same 'ends the program, though the colour stays' (Wait-For { @(Watcher).Count -eq 0 } 10) $true
Same 'and nothing starts at the next sign-in' ('Impossible Wallpapers' -in (Get-Item $run).GetValueNames()) $false
Colour 1; Start-Sleep 3
Same 'and it stays' (Get-ItemProperty $desktop).WallPaper $mine
Open (Join-Path $pack.lumen 'Remove.cmd')
Same 'also after Remove.cmd' (Get-ItemProperty $desktop).WallPaper $mine

'The way back'
$first, $style, $tile = $before -split ' \| '
[void] [Test.Desktop]::SystemParametersInfo(20, 0, $first, 3); $before = Now
Open (Join-Path $pack.lumen 'Use.cmd'); Open (Join-Path $pack.silk 'Use.cmd')
Same 'the second design' (Until 'second' 'silk' 'light') 'light'
$app = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Impossible Wallpapers'
cmd /c $app.UninstallString     # what Settings, Apps runs
Same 'the wallpaper from before' (Now) $before
Same 'no program' @(Watcher).Count 0
Same 'no folder, no app, no start' "$(Test-Path $app.InstallLocation) $(Test-Path $app.PSPath) $('Impossible Wallpapers' -in (Get-Item $run).GetValueNames())" 'False False False'

'A theme pack for one light, and the theme from before'
$themes = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Themes'
$saved = Join-Path $themes 'Mine.theme'     # what "Save" in Settings writes: the picture, how it fills the screen, and the colours of now
[void] (New-Item -ItemType Directory -Path $themes -Force)
Set-Content -LiteralPath $saved -Encoding Unicode -Value @('[Theme]', 'DisplayName=Mine', '[Control Panel\Desktop]', "Wallpaper=$mine", 'TileWallpaper=0', 'WallpaperStyle=10', '[VisualStyles]', 'Path=%SystemRoot%\resources\themes\Aero\Aero.msstyles', 'ColorStyle=NormalColor', 'Size=NormalSize', 'SystemMode=Light', 'AppMode=Dark', '[MasterThemeSelector]', 'MTSM=DABJDKT')
function Theme($file, $picture) {
    Start-Process $file
    [void] (Wait-For { (Now) -match $picture } 30)
    Start-Sleep 3; Get-Process SystemSettings -ErrorAction SilentlyContinue | Stop-Process -Force
}
function Colours { $said = Get-ItemProperty $colours; "$($said.AppsUseLightTheme) $($said.SystemUsesLightTheme)" }
foreach ($design in $designs) {
    foreach ($mode in 'dark', 'light') {
        Theme (Join-Path $pack[$design] "$design-$mode.themepack") "$design-$mode"
        Same "$design, $mode picture" (Until "theme-$design-$mode" $design $mode) $mode
        Same "$design, $mode colour" (Colours) $(if ($mode -eq 'light') { '1 1' } else { '0 0' })
    }
}
Theme $saved 'silk-light'
Same 'the saved theme gives its picture back' (Until 'theme-back' 'silk' 'light') 'light'
Same 'and its colours' (Colours) '0 1'
"$($script:faults) faults"
exit [Math]::Min($script:faults, 1)
