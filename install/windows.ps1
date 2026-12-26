<#
Two pictures of one design, changed when the apps of Windows 11 become dark or light. No administrator, for this account only.

    powershell -ExecutionPolicy Bypass -File windows.ps1            use the two pictures beside this file
    powershell -ExecutionPolicy Bypass -File windows.ps1 -Remove    the wallpaper from before comes back, and nothing stays here

"Use.cmd" and "Remove.cmd" run these two lines, and Settings, Apps lists it as well. It keeps the pictures, a copy of itself, a line that
starts it at sign-in and its place in that list. It waits for Windows to say that something changed and asks for nothing in between.
When you choose another wallpaper yourself, that one stays and this ends.

A design never writes over another one: its files have a name of their own, the wallpaper is changed when they are all there, and only
then the older ones go. So a full disk or a file that is held leaves what was there, and the next run ends well.
#>
param(
    [switch] $Remove,
    [switch] $Watch,                # what the line at sign-in starts
    [string] $Root = 'HKCU:\',      # another branch for a test: then no wallpaper is shown and nothing is started
    [string] $Folder = (Join-Path $env:LOCALAPPDATA 'Impossible Wallpapers')
)
$ErrorActionPreference = 'Stop'
trap { [Console]::Error.WriteLine($_.Exception.Message); exit 1 }     # a sentence, without the lines of this file
$real = $Root -eq 'HKCU:\'
$desktop = Join-Path $Root 'Control Panel\Desktop'
$colours = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
$kind = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Explorer\Wallpapers'
$start = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Run'
$apps = Join-Path $Root 'Software\Microsoft\Windows\CurrentVersion\Uninstall\Impossible Wallpapers'
$own = Join-Path $Root 'Software\Impossible Wallpapers'
$values = 'WallpaperStyle', 'TileWallpaper', 'WallPaper'     # WallPaper last: until then a run that is killed can be repeated
$title = 'Impossible Wallpapers'
$name = 'ImpossibleWallpapers-' + ($Root -replace '[^A-Za-z0-9]', '-')
$here = Join-Path $Folder 'windows.ps1'
$ours = '^[a-z0-9-]+-[0-9a-f]{8}-(light|dark)\.jpg$'     # the design, the start of both checksums, the light

function Get-Value($key, $value) { (Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue).$value }
function Get-Files { if (Test-Path -LiteralPath $Folder) { Get-ChildItem -LiteralPath $Folder -File -Force | Where-Object { ($_.Name -replace '\.new$', '') -match $ours -or $_.Name -in 'windows.ps1', 'windows.ps1.new' } } }
function Test-Own {
    $now = Get-Value $desktop 'WallPaper'
    [bool] $now -and (Split-Path $now) -eq $Folder -and (Split-Path $now -Leaf) -match $ours
}
function Get-Picture($of) { $of -replace '-(light|dark)\.jpg$', $(if ((Get-Value $colours 'AppsUseLightTheme') -eq 0) { '-dark.jpg' } else { '-light.jpg' }) }
function Get-Sum($path) {
    $file = [IO.File]::OpenRead($path)
    try { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($file) | ForEach-Object { $_.ToString('x2') }) } finally { $file.Dispose() }
}

function Show-Picture($path) {
    if (-not $real) { Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value $path; return }
    if (-not ('ImpossibleWallpapers.Desktop' -as [type])) {
        Add-Type -Namespace ImpossibleWallpapers -Name Desktop -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool SystemParametersInfo(int action, int number, string path, int how);'
    }
    if (-not [ImpossibleWallpapers.Desktop]::SystemParametersInfo(20, 0, $path, 3)) { throw "Windows did not take $path" }
}

function Stop-Watch {
    $stop = New-Object Threading.EventWaitHandle($true, 'ManualReset', "Local\$name")     # made here when there is none, so that one that is only starting finds it
    [void] $stop.Set()
    $mutex = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $mutex.WaitOne(10000)) { throw 'The program that changes the picture does not end. Sign out and in again, then repeat this.' } } catch [Threading.AbandonedMutexException] { }
    [void] $stop.Reset(); $stop.Dispose()
    $mutex.ReleaseMutex(); $mutex.Dispose()
}

if ($Watch) {
    Add-Type -Namespace ImpossibleWallpapers -Name Registry -MemberDefinition '[DllImport("advapi32.dll")] public static extern int RegNotifyChangeKeyValue(Microsoft.Win32.SafeHandles.SafeRegistryHandle key, bool below, int what, Microsoft.Win32.SafeHandles.SafeWaitHandle told, bool later);'
    $mutex = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $mutex.WaitOne(0)) { exit } } catch [Threading.AbandonedMutexException] { }
    $stop = New-Object Threading.EventWaitHandle($false, 'ManualReset', "Local\$name")
    $keys = @($colours, $desktop | ForEach-Object { @{ Key = Get-Item -LiteralPath $_; Changed = New-Object Threading.AutoResetEvent($true) } })
    while ($true) {
        foreach ($one in $keys) {     # asked again before the look, so that no change falls between the two
            if ($one.Changed.WaitOne(0) -and [ImpossibleWallpapers.Registry]::RegNotifyChangeKeyValue($one.Key.Handle, $false, 4, $one.Changed.SafeWaitHandle, $true)) { throw 'Windows does not tell when the colour or the wallpaper changes.' }
        }
        if (-not (Test-Own)) { Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue; break }
        $now = Get-Value $desktop 'WallPaper'
        if ((Get-Picture $now) -ne $now) { Show-Picture (Get-Picture $now) }
        $told = [Threading.WaitHandle]::WaitAny(@($stop, $keys[0].Changed, $keys[1].Changed))
        if ($told -eq 0) { break }
        [void] $keys[$told - 1].Changed.Set()     # taken by the wait, and needed above
    }
    $mutex.ReleaseMutex()
    exit
}

if ($Remove) {
    if (-not (Test-Path -LiteralPath $own)) { 'Nothing of Impossible Wallpapers is here.'; exit }
    Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue
    Stop-Watch
    if (Test-Own) {
        $before = Get-Item -LiteralPath (Join-Path $own (Get-Value $own 'Before'))
        $picture = [string] $before.GetValue('WallPaper')     # with the names of folders filled in
        $there = -not $picture -or (Test-Path -LiteralPath $picture)
        foreach ($value in $values) {
            if ($real -and $value -eq 'WallPaper') { Show-Picture $(if ($there) { $picture } else { '' }) }
            if ($value -in $before.GetValueNames()) { Set-ItemProperty -LiteralPath $desktop -Name $value -Value $before.GetValue($value, $null, 'DoNotExpandEnvironmentNames') -Type $before.GetValueKind($value) }
            else { Remove-ItemProperty -LiteralPath $desktop -Name $value -ErrorAction SilentlyContinue }
        }
        if ($there) { 'The wallpaper from before is back.' } else { "The wallpaper from before was $picture, and that file is gone. Choose another one in Settings, Personalization, Background." }
    }
    else { 'Impossible Wallpapers is gone from here, and the wallpaper you chose stays.' }
    foreach ($last in $false, $true) {     # this file goes last: until then Settings, Apps can try once more
        foreach ($file in Get-Files | Where-Object { $last -or $_.FullName -ne $here }) { Remove-Item -LiteralPath $file.FullName -Force -ErrorAction SilentlyContinue }
        if ($held = @(Get-Files | Where-Object { $last -or $_.FullName -ne $here })) { throw "Another program holds $($held.Name -join ' and ') in $Folder. Close it, then take Impossible Wallpapers away once more." }
    }
    if ((Test-Path -LiteralPath $Folder) -and -not (Get-ChildItem -LiteralPath $Folder -Force)) { Remove-Item -LiteralPath $Folder }
    if (Test-Path -LiteralPath $apps) { Remove-Item -LiteralPath $apps -Recurse }
    Remove-Item -LiteralPath $own -Recurse     # last: a run that was killed before this can be repeated
    exit
}

# Nothing is changed before the whole archive is found to be there and right.
$again = 'Unpack the whole archive again, and run this in the folder it makes.'
$sums = @(if (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'pictures.sha256')) { Get-Content -LiteralPath (Join-Path $PSScriptRoot 'pictures.sha256') })
if ($sums.Count -ne 2 -or $sums[0] -notmatch '^([0-9a-f]{64})  ([a-z0-9-]+)-light\.jpg$') { throw "The list pictures.sha256 is not beside this file, or not whole. $again" }
$light, $design = $Matches[1], $Matches[2]
if ($sums[1] -notmatch "^([0-9a-f]{64})  $design-dark\.jpg$") { throw "The list pictures.sha256 is not whole. $again" }
$dark = $Matches[1]
$files = [ordered] @{}
foreach ($one in @('light', $light), @('dark', $dark)) {
    $from = Join-Path $PSScriptRoot "$design-$($one[0]).jpg"
    if (-not (Test-Path -LiteralPath $from)) { throw "$design-$($one[0]).jpg is not beside this file. $again" }
    if ((Get-Sum $from) -ne $one[1]) { throw "$design-$($one[0]).jpg is not whole. $again" }
    $files["$design-$($light.Substring(0, 4))$($dark.Substring(0, 4))-$($one[0]).jpg"] = $from
}
$old = @(Get-Files)
if ($old -and -not (Test-Path -LiteralPath $own)) { throw "$Folder has $($old.Name -join ' and '), and not from here. Move it to another place, then run this again." }

if (-not (Test-Own)) {
    # What is there now is what comes back. A slide show, Spotlight or a picture for each screen is more than one file.
    $now = Get-Item -LiteralPath $desktop
    $screens = @($now.GetValueNames() -match '^TranscodedImageCache_\d+$' | ForEach-Object { ([Text.Encoding]::Unicode.GetString($now.GetValue($_), 24, 520) -split "`0")[0] } | Sort-Object -Unique)
    # A new Windows 11 shows Spotlight and says so in the place of its picture alone.
    if ((Get-Value $kind 'BackgroundType') -in 2, 3 -or $screens.Count -gt 1 -or (Get-Value $desktop 'WallPaper') -like '*\DesktopSpotlight\*') {
        throw 'Your background is a slide show, Spotlight or a picture for each screen, and that could not be brought back afterwards. Choose one picture in Settings, Personalization, Background, then run this again.'
    }
    $picture = [string] $now.GetValue('WallPaper')
    if ($picture -and -not (Test-Path -LiteralPath $picture)) { throw "The picture of your background, $picture, is not in its place any more, so it could not be brought back afterwards. Choose one in Settings, Personalization, Background, then run this again." }
    $turn = 1 + [int] (Get-Value $own 'Before')
    if (-not (Test-Path -LiteralPath $own)) { [void] (New-Item -Path $own) }
    $new = New-Item -Path (Join-Path $own $turn) -Force
    foreach ($value in $values) {
        if ($value -in $now.GetValueNames()) { [void] (New-ItemProperty -LiteralPath $new.PSPath -Name $value -Value $now.GetValue($value, $null, 'DoNotExpandEnvironmentNames') -PropertyType $now.GetValueKind($value)) }
    }
    Set-ItemProperty -LiteralPath $own -Name Before -Value $turn -Type DWord     # in one step from the older one to this one, which is whole
    Get-ChildItem -LiteralPath $own | Where-Object PSChildName -NE "$turn" | Remove-Item -Recurse
}
[void] (New-Item -ItemType Directory -Path $Folder -Force)
foreach ($file in $files.Keys) {
    $to = Join-Path $Folder $file
    if (-not (Test-Path -LiteralPath $to)) { Copy-Item -LiteralPath $files[$file] -Destination "$to.new" -Force; Move-Item -LiteralPath "$to.new" -Destination $to }
}
if ($PSCommandPath -ne $here) { Copy-Item -LiteralPath $PSCommandPath -Destination "$here.new" -Force; Move-Item -LiteralPath "$here.new" -Destination $here -Force }
[void] (New-Item -Path $apps -Force)
$said = @{ DisplayName = $title; Publisher = 'Impossible'; InstallLocation = $Folder; URLInfoAbout = 'https://wallpapers.impossibleos.co'; UninstallString = "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$here`" -Remove" }
foreach ($value in $said.Keys) { Set-ItemProperty -LiteralPath $apps -Name $value -Value $said[$value] }
foreach ($value in 'NoModify', 'NoRepair') { Set-ItemProperty -LiteralPath $apps -Name $value -Value 1 -Type DWord }

Stop-Watch
$picture = Get-Picture (Join-Path $Folder @($files.Keys)[0])
Show-Picture $picture     # first: from here on -Remove knows that it is ours
Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value '10'     # Fill
Set-ItemProperty -LiteralPath $desktop -Name TileWallpaper -Value '0'
if ($real) { Show-Picture $picture }     # Windows reads how to fill the screen when it takes a picture
$line = "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$here`" -Watch"
if (-not (Test-Path -LiteralPath $start)) { [void] (New-Item -Path $start -Force) }
Set-ItemProperty -LiteralPath $start -Name $title -Value "conhost.exe $line"
if ($real) { Start-Process conhost.exe $line }
Get-Files | Where-Object { $_.Name -notin $files.Keys -and $_.Name -ne 'windows.ps1' } | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue }     # one that is held goes with the next run
"$((Get-Culture).TextInfo.ToTitleCase(($design -replace '-', ' '))) is your wallpaper, light and dark. It follows Settings, Personalization, Colors, `"Choose your mode`"."
"To go back: Remove.cmd beside this file, or Settings, Apps, Installed apps, $title, Uninstall."
