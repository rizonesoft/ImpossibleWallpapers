<#
Two pictures of one design, changed when the apps of Windows 11 become dark or light. No administrator, for this account only.

    powershell -ExecutionPolicy Bypass -File windows.ps1            use the two pictures beside this file
    powershell -ExecutionPolicy Bypass -File windows.ps1 -Remove    the wallpaper from before comes back, and nothing stays here

"Use.cmd" and "Remove.cmd" run these two lines, and Settings, Apps lists it as well. It keeps the pictures, a copy of itself, a line that
starts it at sign-in and its place in that list. It waits for Windows to say that something changed and asks for nothing in between.
When you choose another wallpaper yourself, that one stays and this ends.

Each run makes a folder of its own with a name nobody has, writes that name down first, and only what it put there is ever taken away.
The wallpaper is changed when all of it is there, and only then the older folder goes. So a full disk or a file that is held leaves what
was there, and the next run ends well.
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
$all = 'light.jpg', 'dark.jpg', 'windows.ps1'     # what one of our folders holds
$name = 'ImpossibleWallpapers-' + ($Root -replace '[^A-Za-z0-9]', '-')

function Get-Value($key, $value) { (Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue).$value }
function Get-Pieces { @(Get-Value $own 'Pieces') | Where-Object { $_ } | ForEach-Object { Join-Path $Folder $_ } }     # the folders that are ours
function Get-Files($names) { foreach ($piece in Get-Pieces) { foreach ($name in $names) { $file = Join-Path $piece $name; if (Test-Path -LiteralPath $file) { $file } } } }
function Remove-Files($files) { foreach ($file in $files) { Remove-Item -LiteralPath $file -Force -ErrorAction SilentlyContinue } }
function Remove-Folders($folders) { foreach ($one in $folders) { try { [IO.Directory]::Delete($one) } catch { } } }     # an empty one: a file of somebody else keeps it
function Get-Before {     # the settings from before, and the picture they lead to, when it is there
    $key = Get-Item -LiteralPath (Join-Path $own (Get-Value $own 'Before'))
    $picture = [string] $key.GetValue('WallPaper')     # with the names of folders filled in
    $there = -not $picture -or (Test-Path -LiteralPath $picture)
    @{ Key = $key; Picture = $picture; There = $there; Shown = $(if ($there) { $picture } else { '' }) }
}
function Get-Ours {     # the wallpaper of now, when it is one of our pictures
    $now = [string] (Get-Value $desktop 'WallPaper')
    foreach ($piece in Get-Pieces) { if ($now -in (Join-Path $piece 'light.jpg'), (Join-Path $piece 'dark.jpg')) { return $now } }
}
function Test-Own { [bool] (Get-Ours) -or [bool] ((Get-Value $own 'Back') -and [string] (Get-Value $desktop 'WallPaper') -eq (Get-Before).Shown) }     # ours, or on its way back
function Get-Picture($piece) { Join-Path $piece $(if ((Get-Value $colours 'AppsUseLightTheme') -eq 0) { 'dark.jpg' } else { 'light.jpg' }) }
function Get-Sum($path) {
    $file = [IO.File]::OpenRead($path)
    try { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($file) | ForEach-Object { $_.ToString('x2') }) } finally { $file.Dispose() }
}

function Show-Picture($path, $only) {     # $only: the picture that this one follows. Another one was chosen in between, and stays.
    if (-not $real) {
        if ($only -and (Get-Value $desktop 'WallPaper') -ne $only) { return }
        Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value $path -Type String     # as Windows writes it
        return
    }
    if (-not ('ImpossibleWallpapers.Desktop' -as [type])) {
        Add-Type -Namespace ImpossibleWallpapers -Name Desktop -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool SystemParametersInfo(int action, int number, string path, int how);'
    }
    if ($only -and (Get-Value $desktop 'WallPaper') -ne $only) { return }     # after the lines above, which take long the first time
    if (-not [ImpossibleWallpapers.Desktop]::SystemParametersInfo(20, 0, $path, 3)) { throw "Windows did not take $path" }
}

function Show-Word($text) {     # one message of Windows. The icon beside the clock stays until it is taken away.
    if (-not $real) { Set-ItemProperty -LiteralPath $own -Name Said -Value (1 + (Get-Value $own 'Said')) -Type DWord; return }
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $icon = New-Object Windows.Forms.NotifyIcon -Property @{ Icon = [Drawing.SystemIcons]::Information; Text = $title; Visible = $true }
    $icon.ShowBalloonTip(10000, $title, $text, 'Info')
    $icon
}

function Stop-Watch {     # and keeps its place: one that is still starting finds it taken and ends. It is free again with Open-Watch, or when this program ends.
    $stop = New-Object Threading.EventWaitHandle($true, 'ManualReset', "Local\$name")     # made here when there is none, so that one that is only starting finds it
    [void] $stop.Set()
    $script:taken = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $taken.WaitOne(10000)) { throw 'The program that changes the picture does not end. Sign out and in again, then repeat this.' } } catch [Threading.AbandonedMutexException] { }
    [void] $stop.Reset(); $stop.Dispose()
}
function Open-Watch { $taken.ReleaseMutex(); $taken.Dispose() }

if ($Watch) {
    Add-Type -Namespace ImpossibleWallpapers -Name Registry -MemberDefinition '[DllImport("advapi32.dll")] public static extern int RegNotifyChangeKeyValue(Microsoft.Win32.SafeHandles.SafeRegistryHandle key, bool below, int what, Microsoft.Win32.SafeHandles.SafeWaitHandle told, bool later);'
    $mutex = New-Object Threading.Mutex($false, "Local\$name-one")
    try { if (-not $mutex.WaitOne(0)) { exit } } catch [Threading.AbandonedMutexException] { }
    $stop = New-Object Threading.EventWaitHandle($false, 'ManualReset', "Local\$name")
    $keys = @($colours, $desktop | ForEach-Object { @{ Key = Get-Item -LiteralPath $_; Changed = New-Object Threading.AutoResetEvent($true) } })
    $said, $icon = $false, $null
    while ($true) {
        foreach ($one in $keys) {     # asked again before the look, so that no change falls between the two
            if ($one.Changed.WaitOne(0) -and [ImpossibleWallpapers.Registry]::RegNotifyChangeKeyValue($one.Key.Handle, $false, 4, $one.Changed.SafeWaitHandle, $true)) { throw 'Windows does not tell when the colour or the wallpaper changes.' }
        }
        $now = Get-Ours     # read once: what follows from it is only done while it is still there
        if (-not $now) { Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue; break }
        $next = Get-Picture (Split-Path $now)
        $right = $next -eq $now
        if (-not $right -and (Test-Path -LiteralPath $next)) { try { Show-Picture $next $now; $right = $true } catch { } }     # one that is gone or held changes nothing: what is shown stays, and the next change is tried again
        if ($right) { if ($icon) { $icon.Dispose() }; $said, $icon = $false, $null }
        elseif (-not $said) {     # said once, until it goes well again
            $said = $true
            try { $icon = Show-Word "The picture $(Split-Path $next -Leaf) cannot be shown, so the one you see stays. Unpack the design again and open Use.cmd, or open Remove.cmd." } catch { }
        }
        $told = [Threading.WaitHandle]::WaitAny(@($stop, $keys[0].Changed, $keys[1].Changed))
        if ($told -eq 0) { break }
        [void] $keys[$told - 1].Changed.Set()     # taken by the wait, and needed above
    }
    if ($icon) { $icon.Dispose() }
    $mutex.ReleaseMutex()
    exit
}

if ($Remove) {
    if (-not (Test-Path -LiteralPath $own)) { 'Nothing of Impossible Wallpapers is here.'; exit }
    Remove-ItemProperty -LiteralPath $start -Name $title -ErrorAction SilentlyContinue
    Stop-Watch
    if (Test-Own) {
        $before = Get-Before
        Set-ItemProperty -LiteralPath $own -Name Back -Value 1 -Type DWord     # so that a run that is killed on the way goes on
        foreach ($value in $values) {
            if ($value -eq 'WallPaper') { Show-Picture $before.Shown }     # it writes the place as plain text, and the next line as it was
            if ($value -in $before.Key.GetValueNames()) { Set-ItemProperty -LiteralPath $desktop -Name $value -Value $before.Key.GetValue($value, $null, 'DoNotExpandEnvironmentNames') -Type $before.Key.GetValueKind($value) }
            else { Remove-ItemProperty -LiteralPath $desktop -Name $value -ErrorAction SilentlyContinue }
        }
        if ($before.There) { 'The wallpaper from before is back.' } else { "The wallpaper from before was $($before.Picture), and that file is gone. Choose another one in Settings, Personalization, Background." }
    }
    else { 'Impossible Wallpapers is gone from here, and the wallpaper you chose stays.' }
    foreach ($names in @('light.jpg', 'dark.jpg'), @('windows.ps1')) {     # the program goes last, and only after it is written down that nothing else is left to do
        if ($names -eq 'windows.ps1') { Set-ItemProperty -LiteralPath $own -Name Last -Value 1 -Type DWord }
        Remove-Files (Get-Files $names)
        if ($held = @(Get-Files $names)) { throw "Another program holds $($held -join ' and '). Close it, then take Impossible Wallpapers away once more." }
    }
    Remove-Folders (@(Get-Pieces) + $Folder)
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
foreach ($one in @('light', $light), @('dark', $dark)) {
    $from = Join-Path $PSScriptRoot "$design-$($one[0]).jpg"
    if (-not (Test-Path -LiteralPath $from)) { throw "$design-$($one[0]).jpg is not beside this file. $again" }
    if ((Get-Sum $from) -ne $one[1]) { throw "$design-$($one[0]).jpg is not whole. $again" }
}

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
$old = @(Get-Value $own 'Pieces' | Where-Object { $_ })
do { $new = "$design-$([Guid]::NewGuid().ToString('N').Substring(0, 8))"; $piece = Join-Path $Folder $new } while (Test-Path -LiteralPath $piece)
$here = Join-Path $piece 'windows.ps1'
Set-ItemProperty -LiteralPath $own -Name Last -Value 0 -Type DWord
Set-ItemProperty -LiteralPath $own -Name Pieces -Value ([string[]] ($old + $new)) -Type MultiString     # before it is there
[void] (New-Item -ItemType Directory -Path $Folder -Force)
try { [void] (New-Item -ItemType Directory -Path $piece) }     # new, so that nothing in it is of somebody else
catch { Set-ItemProperty -LiteralPath $own -Name Pieces -Value ([string[]] $old) -Type MultiString; throw }
try {
    # The program first. Settings runs whatever is called windows.ps1, so half of it never has that name: it comes under one that every version of this takes away.
    $whole = Join-Path $piece 'light.jpg'
    Copy-Item -LiteralPath $PSCommandPath -Destination $whole
    Move-Item -LiteralPath $whole -Destination $here
    foreach ($mode in 'light', 'dark') { Copy-Item -LiteralPath (Join-Path $PSScriptRoot "$design-$mode.jpg") -Destination (Join-Path $piece "$mode.jpg") }
}
catch {
    Remove-Files ($all | ForEach-Object { Join-Path $piece $_ })
    Remove-Folders $piece
    if (-not (Test-Path -LiteralPath $piece)) { Set-ItemProperty -LiteralPath $own -Name Pieces -Value ([string[]] $old) -Type MultiString }     # one that is held stays ours
    throw "The pictures could not be written, so your wallpaper is as it was. $($_.Exception.Message) Then run this again."
}
# What Settings, Apps runs: the newest program in a folder of ours. When a run that took it away was killed right after the last one, this line ends it.
# When the program is gone for another reason, nothing is thrown away.
$quoted = { "'" + ($args[0] -replace "'", "''") + "'" }
$test = if ($real) { '' } else { " -Root $(& $quoted $Root) -Folder $(& $quoted $Folder)" }
$away = "`$own = Get-ItemProperty -LiteralPath $(& $quoted $own); `$folders = @(`$own.Pieces | Where-Object { `$_ } | ForEach-Object { Join-Path $(& $quoted $Folder) `$_ }); [array]::Reverse(`$folders); " +
    "foreach (`$one in `$folders) { `$file = Join-Path `$one 'windows.ps1'; if (Test-Path -LiteralPath `$file) { & `$file -Remove$test; exit `$LASTEXITCODE } }; " +
    "if (`$own.Last -ne 1) { 'A file is missing. Open Remove.cmd in the folder of a ZIP.'; exit 1 }; " +
    "foreach (`$one in `$folders + $(& $quoted $Folder)) { try { [IO.Directory]::Delete(`$one) } catch { } }; Remove-Item -LiteralPath $(& $quoted $apps), $(& $quoted $own) -Recurse"
if (-not (Test-Path -LiteralPath $apps)) { [void] (New-Item -Path $apps -Force) }
$said = [ordered] @{ UninstallString = "powershell.exe -NoProfile -ExecutionPolicy Bypass -Command `"$away`""; Publisher = 'Impossible'; InstallLocation = $Folder; URLInfoAbout = 'https://wallpapers.impossibleos.co'; DisplayName = $title }     # the name last: only then it is listed
foreach ($value in $said.Keys) { Set-ItemProperty -LiteralPath $apps -Name $value -Value $said[$value] }
foreach ($value in 'NoModify', 'NoRepair') { Set-ItemProperty -LiteralPath $apps -Name $value -Value 1 -Type DWord }

Stop-Watch
$picture = Get-Picture $piece
Show-Picture $picture     # first: from here on -Remove knows that it is ours
Set-ItemProperty -LiteralPath $own -Name Back -Value 0 -Type DWord
Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value '10'     # Fill
Set-ItemProperty -LiteralPath $desktop -Name TileWallpaper -Value '0'
if ($real) { Show-Picture $picture }     # Windows reads how to fill the screen when it takes a picture
$line = "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$here`" -Watch"
if (-not (Test-Path -LiteralPath $start)) { [void] (New-Item -Path $start -Force) }
Set-ItemProperty -LiteralPath $start -Name $title -Value "conhost.exe $line"
Open-Watch
if ($real) { Start-Process conhost.exe $line }
Remove-Files (Get-Files $all | Where-Object { (Split-Path $_) -ne $piece })
Remove-Folders (Get-Pieces | Where-Object { $_ -ne $piece })
$held = @(Get-Files $all | Where-Object { (Split-Path $_) -ne $piece } | ForEach-Object { Split-Path (Split-Path $_) -Leaf } | Sort-Object -Unique)     # one that is held goes with the next run
Set-ItemProperty -LiteralPath $own -Name Pieces -Value ([string[]] ($held + $new)) -Type MultiString
"$((Get-Culture).TextInfo.ToTitleCase(($design -replace '-', ' '))) is your wallpaper, light and dark. It follows Settings, Personalization, Colors, `"Choose your mode`"."
"To go back: Remove.cmd beside this file, or Settings, Apps, Installed apps, $title, Uninstall."
