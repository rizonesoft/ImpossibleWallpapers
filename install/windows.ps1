<#
Two pictures of one design, changed when the apps of Windows 11 become dark or light. No administrator, for this account only.

    powershell -ExecutionPolicy Bypass -File windows.ps1            use the two pictures beside this file
    powershell -ExecutionPolicy Bypass -File windows.ps1 -Remove    the wallpaper from before comes back, and nothing stays here

It keeps the pictures, a copy of itself and a line that starts it at sign-in. It waits for Windows to say that the colour changed and
asks for nothing in between. When you choose another wallpaper yourself, that one stays and this ends.
#>
param(
    [switch] $Remove,
    [switch] $Force,                # also over a slide show, Spotlight, or a picture for each screen; those cannot be brought back
    [switch] $Watch,                # what the line at sign-in starts
    [string] $Root = 'HKCU:\',      # another branch for a test: then no wallpaper is shown and nothing is started
    [string] $Folder = (Join-Path $env:LOCALAPPDATA 'Impossible Wallpapers')
)
$ErrorActionPreference = 'Stop'
$real = $Root -eq 'HKCU:\'
$desktop = Join-Path $Root 'Control Panel\Desktop'
$colours = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
$kind = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Explorer\Wallpapers'
$start = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Run'
$own = Join-Path $Root 'Software\Impossible Wallpapers'
$values = 'WallpaperStyle', 'TileWallpaper', 'WallPaper'     # WallPaper last: until then a run that is killed can be repeated
$title = 'Impossible Wallpapers'
$name = 'ImpossibleWallpapers-' + ($Root -replace '[^A-Za-z0-9]', '-')

function Get-Value($key, $value) { (Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue).$value }
function Get-Picture { Join-Path $Folder $(if ((Get-Value $colours 'AppsUseLightTheme') -eq 0) { 'dark.jpg' } else { 'light.jpg' }) }
function Test-Own { (Get-Value $desktop 'WallPaper') -in (Join-Path $Folder 'light.jpg'), (Join-Path $Folder 'dark.jpg') }

function Show-Picture($path) {
    if (-not $real) { Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value $path; return }
    if (-not ('ImpossibleWallpapers.Desktop' -as [type])) {
        Add-Type -Namespace ImpossibleWallpapers -Name Desktop -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool SystemParametersInfo(int action, int number, string path, int how);'
    }
    if (-not [ImpossibleWallpapers.Desktop]::SystemParametersInfo(20, 0, $path, 3)) { throw "Windows did not take $path" }
}

function Stop-Watch {
    $stop = $null
    if ([Threading.EventWaitHandle]::TryOpenExisting("Local\$name", [ref] $stop)) { [void] $stop.Set(); $stop.Dispose() }
    $mutex = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $mutex.WaitOne(10000)) { throw 'The program that changes the picture does not end. Sign out and in again, then repeat this.' } } catch [Threading.AbandonedMutexException] { }
    $mutex.ReleaseMutex(); $mutex.Dispose()
}

if ($Watch) {
    Add-Type -Namespace ImpossibleWallpapers -Name Registry -MemberDefinition '[DllImport("advapi32.dll")] public static extern int RegNotifyChangeKeyValue(Microsoft.Win32.SafeHandles.SafeRegistryHandle key, bool below, int what, Microsoft.Win32.SafeHandles.SafeWaitHandle told, bool later);'
    $mutex = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $mutex.WaitOne(0)) { exit } } catch [Threading.AbandonedMutexException] { }
    $stop = New-Object Threading.EventWaitHandle($false, 'ManualReset', "Local\$name")
    $changed = New-Object Threading.AutoResetEvent($false)
    $key = Get-Item -LiteralPath $colours
    while ($true) {
        # asked before the look, so that no change falls between the two
        if ([ImpossibleWallpapers.Registry]::RegNotifyChangeKeyValue($key.Handle, $false, 4, $changed.SafeWaitHandle, $true)) { throw 'Windows does not tell when the colour changes.' }
        if (-not (Test-Own)) { Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue; break }
        $picture = Get-Picture
        if ((Get-Value $desktop 'WallPaper') -ne $picture) { Show-Picture $picture }
        if ([Threading.WaitHandle]::WaitAny(@($stop, $changed)) -eq 0) { break }
    }
    $mutex.ReleaseMutex()
    exit
}

if ($Remove) {
    if (-not (Test-Path -LiteralPath $own)) { 'Nothing of Impossible Wallpapers is here.'; exit }
    Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue
    Stop-Watch
    if (Test-Own) {
        $before = Get-Item -LiteralPath $own
        foreach ($value in $values) {
            if ($real -and $value -eq 'WallPaper') { Show-Picture ([string] $before.GetValue($value)) }
            if ($value -in $before.GetValueNames()) { Set-ItemProperty -LiteralPath $desktop -Name $value -Value $before.GetValue($value, $null, 'DoNotExpandEnvironmentNames') -Type $before.GetValueKind($value) }
            else { Remove-ItemProperty -LiteralPath $desktop -Name $value -ErrorAction SilentlyContinue }
        }
        'The wallpaper from before is back.'
    }
    else { 'Impossible Wallpapers is gone from here, and the wallpaper you chose stays.' }
    foreach ($file in 'light.jpg', 'dark.jpg', 'windows.ps1') { Remove-Item -Path (Join-Path $Folder $file), (Join-Path $Folder "$file.new") -ErrorAction SilentlyContinue }
    if ((Test-Path -LiteralPath $Folder) -and -not (Get-ChildItem -LiteralPath $Folder -Force)) { Remove-Item -LiteralPath $Folder }
    Remove-Item -LiteralPath $own -Recurse     # last: a run that was killed before this can be repeated
    exit
}

$pictures = foreach ($mode in 'light', 'dark') {
    $found = @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter "*-$mode.jpg")
    if ($found.Count -ne 1) { throw "Beside this file there has to be one picture that ends in -$mode.jpg. Unpack the whole archive first." }
    $found[0]
}
$design = $pictures[0].Name -replace '-light\.jpg$', ''
if ($pictures[1].Name -ne "$design-dark.jpg") { throw 'The two pictures beside this file are not of one design. Unpack the whole archive first.' }
if (-not (Test-Own)) {
    # What is there now is what comes back. A slide show, Spotlight or a picture for each screen is more than one file.
    $now = Get-Item -LiteralPath $desktop
    $screens = @($now.GetValueNames() -match '^TranscodedImageCache_\d+$' | ForEach-Object { ([Text.Encoding]::Unicode.GetString($now.GetValue($_), 24, 520) -split "`0")[0] } | Sort-Object -Unique)
    if (-not $Force -and ((Get-Value $kind 'BackgroundType') -in 2, 3 -or $screens.Count -gt 1)) {
        throw 'Your background is a slide show, Spotlight or a picture for each screen, and that cannot be brought back afterwards. Choose one picture in Settings, Personalization, Background first, or add -Force.'
    }
    $new = New-Item -Path "$own.new" -Force
    foreach ($value in $values) {
        if ($value -in $now.GetValueNames()) { [void] (New-ItemProperty -LiteralPath $new.PSPath -Name $value -Value $now.GetValue($value, $null, 'DoNotExpandEnvironmentNames') -PropertyType $now.GetValueKind($value)) }
    }
    if (Test-Path -LiteralPath $own) { Remove-Item -LiteralPath $own -Recurse }
    Rename-Item -LiteralPath "$own.new" -NewName (Split-Path $own -Leaf)     # there as a whole, or not at all
}
[void] (New-Item -ItemType Directory -Path $Folder -Force)
$here = Join-Path $Folder 'windows.ps1'
$files = [ordered] @{ 'light.jpg' = $pictures[0].FullName; 'dark.jpg' = $pictures[1].FullName; 'windows.ps1' = $PSCommandPath }
foreach ($file in $files.Keys) { Copy-Item -LiteralPath $files[$file] -Destination (Join-Path $Folder "$file.new") -Force }
Stop-Watch
foreach ($file in $files.Keys) { Move-Item -LiteralPath (Join-Path $Folder "$file.new") -Destination (Join-Path $Folder $file) -Force }
Show-Picture (Get-Picture)     # first: from here on -Remove knows that it is ours
Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value '10'     # Fill
Set-ItemProperty -LiteralPath $desktop -Name TileWallpaper -Value '0'
if ($real) { Show-Picture (Get-Picture) }     # Windows reads how to fill the screen when it takes a picture
$line = "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$here`" -Watch"
if (-not (Test-Path -LiteralPath $start)) { [void] (New-Item -Path $start -Force) }
Set-ItemProperty -LiteralPath $start -Name $title -Value "conhost.exe $line"
if ($real) { Start-Process conhost.exe $line }
"$((Get-Culture).TextInfo.ToTitleCase($design)) is your wallpaper, light and dark. It follows Settings, Personalization, Colors, `"Choose your mode`"."
"To go back: powershell -ExecutionPolicy Bypass -File `"$here`" -Remove"
