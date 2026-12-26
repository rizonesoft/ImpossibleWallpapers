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

$design='silk'; Colour 1; Open (Join-Path $pack[$design] 'Use.cmd'); Colour 0; Start-Sleep 5
'A picture that is gone'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
function Read-Message {     # what the messages of Windows say now
    $every, $children = [Windows.Automation.Condition]::TrueCondition, [Windows.Automation.TreeScope]::Children
    foreach ($window in [Windows.Automation.AutomationElement]::RootElement.FindAll($children, $every)) {
        if ($window.Current.ClassName -eq 'Windows.UI.Core.CoreWindow') { foreach ($one in $window.FindAll([Windows.Automation.TreeScope]::Descendants, $every)) { $one.Current.Name } }
    }
}
$light = (Get-ItemProperty $desktop).WallPaper -replace 'dark\.jpg$', 'light.jpg'; $away = $light -replace 'light\.jpg$', 'away.jpg'
Rename-Item -LiteralPath $light -NewName 'away.jpg'; Colour 1
foreach ($n in 1..12) {
    Start-Sleep 1; $area = [Windows.Forms.Screen]::PrimaryScreen.Bounds; $seen = New-Object Drawing.Bitmap $area.Width, $area.Height
    $on = [Drawing.Graphics]::FromImage($seen); $on.CopyFromScreen(0, 0, 0, 0, $seen.Size); $on.Dispose(); $seen.Save((Join-Path (Resolve-Path $Out) "msg$n.png"))
    foreach ($window in [Windows.Automation.AutomationElement]::RootElement.FindAll('Children', [Windows.Automation.Condition]::TrueCondition)) { "$n $($window.Current.ClassName) | $($window.Current.Name)" }
}
Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\PushNotifications' -ErrorAction SilentlyContinue | Format-List | Out-String
Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Notifications\Settings' -ErrorAction SilentlyContinue | Out-String
Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\Explorer','HKCU:\SOFTWARE\Policies\Microsoft\Windows\Explorer' -ErrorAction SilentlyContinue | Format-List | Out-String
"icons: " + (Get-ChildItem 'HKCU:\Control Panel\NotifyIconSettings' -ErrorAction SilentlyContinue | ForEach-Object { $_.GetValue('ExecutablePath') + ' ' + $_.GetValue('InitialTooltip') }) -join '; '
Get-Service WpnService, 'WpnUserService*' | Out-String
Same 'Windows says so' (Wait-For { (Read-Message) -match 'light.jpg cannot be shown' } 30) $true
Same 'and what is shown stays' (Until 'gone' $design 'dark') 'dark'
Rename-Item -LiteralPath $away -NewName 'light.jpg'; Colour 0; Start-Sleep 2; Colour 1
Same 'and it changes when the picture is there again' (Until 'gone-back' $design 'light') 'light'
Colour 0; Start-Sleep 3

exit 0
