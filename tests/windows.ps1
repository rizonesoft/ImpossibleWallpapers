<#
install/windows.ps1 on a branch of the registry that is its own: no wallpaper is shown and nothing of the person is touched.

    powershell -NoProfile -ExecutionPolicy Bypass -File tests/windows.ps1
#>
$ErrorActionPreference = 'Stop'
$branch = "HKCU:\Software\Impossible Wallpapers test $PID\"
$place = Join-Path ([IO.Path]::GetTempPath()) "impossible-wallpapers-test-$PID"
$folder = Join-Path $place 'in use'
$desktop = "$($branch)Control Panel\Desktop"
$colours = "$($branch)Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
$kind = "$($branch)Software\Microsoft\Windows\CurrentVersion\Explorer\Wallpapers"
$start = "$($branch)Software\Microsoft\Windows\CurrentVersion\Run"
$own = "$($branch)Software\Impossible Wallpapers"
$apps = "$($branch)Software\Microsoft\Windows\CurrentVersion\Uninstall\Impossible Wallpapers"
$source = Join-Path (Split-Path $PSScriptRoot) 'install\windows.ps1'
$script:faults = 0

function Same($what, $got, $want) {
    if (($got | Out-String).Trim() -ceq ($want | Out-String).Trim()) { "  right: $what" }
    else { $script:faults++; "  WRONG: $what`n    has    $(($got | Out-String).Trim())`n    wanted $(($want | Out-String).Trim())" }
}
function Pack($design) {
    $to = Join-Path $place $design
    [void] (New-Item -ItemType Directory -Path $to -Force)
    foreach ($mode in 'light', 'dark') { Set-Content -LiteralPath (Join-Path $to "$design-$mode.jpg") -Value "$design by $mode" -NoNewline }
    $sums = foreach ($mode in 'light', 'dark') { "$(Sum (Join-Path $to "$design-$mode.jpg"))  $design-$mode.jpg" }
    [IO.File]::WriteAllText((Join-Path $to 'pictures.sha256'), ($sums -join "`n") + "`n")
    Copy-Item -LiteralPath $source -Destination $to
    Join-Path $to 'windows.ps1'
}
function Sum($path) { $all = [Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($path)); -join ($all | ForEach-Object { $_.ToString('x2') }) }
function There($design, $mode) { Join-Path $folder "$design-$((Sum (Join-Path $place "$design\$design-light.jpg")).Substring(0, 4))$((Sum (Join-Path $place "$design\$design-dark.jpg")).Substring(0, 4))-$mode.jpg" }     # where a picture is kept
function Line($file, $more) { "-NoProfile -ExecutionPolicy Bypass -File `"$file`" -Root `"$branch\`" -Folder `"$folder`" $more" }     # the last \ of a word in quotes is written twice
function Run($file, $more = '') {
    $said = Join-Path $place 'said'
    $done = Start-Process powershell.exe (Line $file $more) -Wait -PassThru -NoNewWindow -RedirectStandardOutput $said -RedirectStandardError "$said.error"
    [pscustomobject] @{ Code = $done.ExitCode; Said = (Get-Content -LiteralPath $said, "$said.error" -Raw) -join '' }
}
function Watch { Start-Process powershell.exe (Line (Join-Path $folder 'windows.ps1') '-Watch') -PassThru -NoNewWindow }
function Until($what, [scriptblock] $true_) {
    for ($turn = 0; $turn -lt 150 -and -not (& $true_); $turn++) { Start-Sleep -Milliseconds 200 }
    Same $what ([bool] (& $true_)) $true
}
function State { foreach ($value in (Get-Item -LiteralPath $desktop).GetValueNames() | Sort-Object) { "$value $((Get-Item -LiteralPath $desktop).GetValueKind($value)) $((Get-Item -LiteralPath $desktop).GetValue($value, $null, 'DoNotExpandEnvironmentNames') -join ',')" } }
function Now { (Get-ItemProperty -LiteralPath $desktop).WallPaper }
function Colour($light) { Set-ItemProperty -LiteralPath $colours -Name AppsUseLightTheme -Value $light -Type DWord }
function Fresh([hashtable] $values = @{}) {
    if (Test-Path -LiteralPath $branch) { Remove-Item -LiteralPath $branch -Recurse }
    foreach ($key in $desktop, $colours, $kind, $start) { [void] (New-Item -Path $key -Force) }
    foreach ($name in $values.Keys) { [void] (New-ItemProperty -LiteralPath $desktop -Name $name -Value $values[$name][1] -PropertyType $values[$name][0]) }
    Colour 1
    State
}
function Gone { "own $(Test-Path -LiteralPath $own), new $(Test-Path -LiteralPath "$own.new"), start $(@((Get-Item -LiteralPath $start).GetValueNames()).Count), apps $(Test-Path -LiteralPath $apps), folder $(Test-Path -LiteralPath $folder)" }
$nothing = 'own False, new False, start 0, apps False, folder False'
$usual = @{ WallPaper = 'String', "$place\cat.jpg"; WallpaperStyle = 'String', '6'; TileWallpaper = 'String', '1'; Other = 'String', 'x' }

try {
    [void] (New-Item -ItemType Directory -Path $place -Force)
    foreach ($one in 'cat', 'dog', 'bird', 'cow') { Set-Content -LiteralPath (Join-Path $place "$one.jpg") -Value $one }     # pictures of the person
    $env:IMPOSSIBLE_TEST = $place
    $silk, $lumen = (Pack 'silk'), (Pack 'lumen')
    $light, $dark, $light2, $dark2 = (There 'silk' 'light'), (There 'silk' 'dark'), (There 'lumen' 'light'), (There 'lumen' 'dark')

    'What was there comes back, with its kind or its absence'
    foreach ($case in $usual, @{ WallPaper = 'ExpandString', '%IMPOSSIBLE_TEST%\cow.jpg'; WallpaperStyle = 'String', '10' }, @{ WallPaper = 'String', '' }, @{}) {
        $before = Fresh $case
        $did = Run $silk
        Same 'it says which design is there' ($did.Said -match '^Silk is your wallpaper' -and $did.Code -eq 0) $true
        Same 'the light picture' (Now) $light
        Same 'the start at sign-in' ((Get-ItemProperty -LiteralPath $start).'Impossible Wallpapers' -match '-Watch$') $true
        Same 'Settings can take it away' (Get-ItemProperty -LiteralPath $apps).UninstallString "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$(Join-Path $folder 'windows.ps1')`" -Remove"
        Same 'removed' (Run $silk '-Remove').Code 0
        Same 'as before' (State) $before
        Same 'nothing is left' (Gone) $nothing
    }

    'Two designs, one after the other'
    $before = Fresh $usual
    [void] (Run $silk); Colour 0; [void] (Run $lumen)
    Same 'the dark one of the second' "$(Now) $(Get-Content -LiteralPath $dark2 -Raw)" "$dark2 lumen by dark"
    Same 'and the first is gone' (@(Get-ChildItem -LiteralPath $folder).Name -join ' ') "$(Split-Path $dark2 -Leaf) $(Split-Path $light2 -Leaf) windows.ps1"
    [void] (Run (Join-Path $folder 'windows.ps1') '-Remove')     # the copy that stays when the archive is gone
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'The program that changes them'
    $before = Fresh $usual
    [void] (Run $silk); Colour 0
    $one = Watch
    Until 'a colour that changed before the start is caught up' { (Now) -eq $dark }
    Colour 1; Until 'then light' { (Now) -eq $light }
    Colour 0; Until 'then dark' { (Now) -eq $dark }
    $two = Watch
    Same 'a second one ends at once' $two.WaitForExit(20000) $true
    Same 'and the first one goes on' $one.HasExited $false
    [void] (Run $lumen)
    Same 'another design ends it, so that no old one runs' $one.WaitForExit(5000) $true
    $one = Watch
    Colour 1; Until 'the new one works' { (Now) -eq $light2 }
    [void] (Run $silk '-Remove')
    Same '-Remove ends it' $one.WaitForExit(5000) $true
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'A program that is only starting when it is ended'
    foreach ($wait in 0, 300, 600, 900, 1200) {
        [void] (Run $silk)
        $one = Watch; Start-Sleep -Milliseconds $wait
        $did = Run $lumen
        Same "after $wait ms, the next design is there" "$($did.Code) $((Now) -in $light2, $dark2)" '0 True'
        [void] (Run $silk '-Remove')
        Same 'and no program is left' $one.WaitForExit(15000) $true
        Same 'as before' (State) $before
        Same 'nothing is left' (Gone) $nothing
    }

    'A wallpaper that is chosen in between'
    [void] (Fresh $usual); [void] (Run $silk)
    $one = Watch
    Start-Sleep 3
    Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value "$place\dog.jpg"     # and the colour stays as it is
    Same 'ends the program at once' $one.WaitForExit(20000) $true
    Same 'stays' (Now) "$place\dog.jpg"
    Same 'and nothing starts at sign-in' @((Get-Item -LiteralPath $start).GetValueNames()).Count 0
    [void] (Run $silk '-Remove')
    Same 'stays after -Remove' (Now) "$place\dog.jpg"
    Same 'nothing is left' (Gone) $nothing
    [void] (Run $silk); $mine = "$place\bird.jpg"; Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value $mine; [void] (Run $lumen); [void] (Run $lumen '-Remove')
    Same 'and is the one that comes back after the next design' (Now) $mine

    'A run that is killed'
    $text = Get-Content -LiteralPath $source -Raw
    $steps = @([regex]::Matches($text, '(?m)^    (?:\$new =|foreach \(\$value|if \(-not \(Test-Path -LiteralPath \$own|Set-ItemProperty -LiteralPath \$own|Get-ChildItem -LiteralPath \$own|if \(-not \(Test-Path -LiteralPath \$to)|^(?:Stop-Watch|\[void\]|foreach|if \(\$PSCommandPath|Show-Picture|Set-ItemProperty|\$line|Get-Files)') | Where-Object { $_.Index -gt $text.IndexOf('$old = @(Get-Files)') })
    $steps += [regex]::Matches($text, 'Move-Item') | ForEach-Object { $_ }     # between a copy and its name
    Same 'the steps are found' ($steps.Count -ge 15) $true
    foreach ($step in $steps) {
        $cut = Pack 'cut'
        Set-Content -LiteralPath $cut -Value $text.Insert($step.Index, "[Environment]::Exit(9)`n") -NoNewline
        foreach ($over in $false, $true) {
            $where = "line $(($text.Substring(0, $step.Index) -split "`n").Count)$(if ($over) { ' over another design' })"
            foreach ($then in 'back', 'again') {
                $before = Fresh $usual
                if ($over) { [void] (Run $silk); Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value "$place\dog.jpg"; Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value '2'; $before = State }
                Same "$where kills it" (Run $cut).Code 9
                if ($then -eq 'again') { Same "$where, then again" "$((Run $lumen).Code) $(Now)" "0 $light2" }
                [void] (Run $(if ($over) { Join-Path $folder 'windows.ps1' } else { $lumen }) '-Remove')
                Same "$where, then $then and back" "$(State) $(Gone)" "$before $nothing"
            }
        }
    }
    $steps = @([regex]::Matches($text, '(?m)^            (?:if \(\$value -in \$before)|^        (?:foreach \(\$file in Get|if \(\$held)|^    (?:Stop-Watch|foreach \(\$last|if \(\(Test-Path|if \(Test-Path|Remove-Item)') | Where-Object { $_.Index -gt $text.IndexOf('if ($Remove)') -and $_.Index -lt $text.IndexOf('$again =') })
    Same 'the steps back are found' ($steps.Count -ge 8) $true
    foreach ($step in $steps) {
        foreach ($turn in 1, 2, 3) {
            if ($turn -gt $(if ($text.Substring($step.Index) -match '^ {12}') { 3 } elseif ($text.Substring($step.Index) -match '^ {8}') { 2 } else { 1 })) { continue }     # three values, and two rounds of files
            $before = Fresh $usual
            [void] (Run $silk)
            $cut = Pack 'cut'
            Set-Content -LiteralPath $cut -Value $text.Insert($step.Index, "if (++`$script:turn -eq $turn) { [Environment]::Exit(9) }`n") -NoNewline
            $where = "back, line $(($text.Substring(0, $step.Index) -split "`n").Count), turn $turn"
            Same "$where kills it" (Run $cut '-Remove').Code 9
            [void] (Run $silk '-Remove')
            Same "$where, then again" (State) $before
            Same "$where, nothing is left" (Gone) $nothing
        }
    }

    'What it refuses'
    $screen = { param($path) $bytes = New-Object byte[] 800; [void] [Text.Encoding]::Unicode.GetBytes($path, 0, $path.Length, $bytes, 24); , $bytes }
    foreach ($case in 'a slide show', 'Spotlight', 'a picture for each screen', 'Spotlight of a new Windows') {
        $before = Fresh ($usual + $(if ($case -like 'a picture*') { @{ TranscodedImageCache_000 = 'Binary', (& $screen 'C:\a.jpg'); TranscodedImageCache_001 = 'Binary', (& $screen 'C:\b.jpg') } } else { @{} }))
        if ($case -like '*new Windows') { Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value 'C:\Windows\SystemApps\MicrosoftWindows.Client.CBS_cw5n1h2txyewy\DesktopSpotlight\Assets\Images\image_0.jpg'; $before = State }
        elseif ($case -notlike 'a picture*') { Set-ItemProperty -LiteralPath $kind -Name BackgroundType -Value $(if ($case -eq 'Spotlight') { 3 } else { 2 }) -Type DWord }
        $did = Run $silk
        Same "$case, with a reason" ($did.Code -ne 0 -and ($did.Said -replace '\s+', ' ') -match 'could not be brought back') $true
        Same "$case, untouched" (State) $before
        Same "$case, nothing is left" (Gone) $nothing
    }
    $before = Fresh ($usual + @{ TranscodedImageCache_000 = 'Binary', (& $screen 'C:\a.jpg'); TranscodedImageCache_001 = 'Binary', (& $screen 'C:\a.jpg') })
    Same 'one picture on two screens is taken' (Run $silk).Code 0
    [void] (Run $silk '-Remove')
    $before = Fresh $usual
    $wrong = { param($what, [scriptblock] $spoil) $half = Pack 'half'; & $spoil (Join-Path $place 'half'); $did = Run $half; Same "$what, with a reason" ($did.Code -ne 0 -and ($did.Said -replace '\s+', ' ') -match 'Unpack the whole archive again') $true; Same "$what, untouched" "$(State) $(Gone)" "$before $nothing" }
    & $wrong 'a picture that is missing' { Remove-Item -LiteralPath "$($args[0])\half-dark.jpg" }
    & $wrong 'an empty picture' { [IO.File]::WriteAllText("$($args[0])\half-dark.jpg", '') }
    & $wrong 'half a picture' { [IO.File]::WriteAllText("$($args[0])\half-light.jpg", 'half by') }
    & $wrong 'the dark picture twice' { Copy-Item -LiteralPath "$($args[0])\half-dark.jpg" -Destination "$($args[0])\half-light.jpg" -Force }
    & $wrong 'no list' { Remove-Item -LiteralPath "$($args[0])\pictures.sha256" }
    & $wrong 'half a list' { [IO.File]::WriteAllLines("$($args[0])\pictures.sha256", @(Get-Content -LiteralPath "$($args[0])\pictures.sha256" -TotalCount 1)) }

    'Files of somebody else'
    [void] (New-Item -ItemType Directory -Path $folder -Force); Set-Content -LiteralPath (Join-Path $folder 'windows.ps1') -Value 'mine'
    $did = Run $silk
    Same 'one with a name of ours is not written over' "$($did.Code -ne 0) $(($did.Said -replace '\s+', ' ') -match 'not from here') $(Get-Content -LiteralPath (Join-Path $folder 'windows.ps1'))" 'True True mine'
    Remove-Item -LiteralPath (Join-Path $folder 'windows.ps1'); Set-Content -LiteralPath (Join-Path $folder 'light.jpg') -Value 'mine'
    [void] (Run $silk); [void] (Run $lumen); [void] (Run $lumen '-Remove')
    Same 'another one outlives two designs and -Remove' "$(@(Get-ChildItem -LiteralPath $folder).Name) $(Get-Content -LiteralPath (Join-Path $folder 'light.jpg'))" 'light.jpg mine'
    Same 'as before' (State) $before
    Remove-Item -LiteralPath $folder -Recurse

    'A file that cannot be written: the disk is full, or another program holds it'
    [void] (Run $silk)
    foreach ($file in $light2, $dark2, (Join-Path $folder 'windows.ps1')) {
        $held = [IO.File]::Open("$file.new", 'Create', 'Write', 'None')
        try { $did = Run $lumen; Same "$(Split-Path $file -Leaf) is no success" ($did.Code -ne 0 -and $did.Said.Length -gt 20) $true } finally { $held.Dispose() }
        Same 'the first design is still there, whole' "$(Now) $(Get-Content -LiteralPath $light -Raw) $(Get-Content -LiteralPath $dark -Raw)" "$light silk by light silk by dark"
    }
    Same 'the next run ends well' "$((Run $lumen).Code) $(Now)" "0 $light2"
    [void] (Run $silk '-Remove')
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing
    [void] (Run $silk)
    $held = [IO.File]::Open("$light2.new", 'Create', 'Write', 'None')
    try { [void] (Run $lumen) } finally { $held.Dispose() }
    [void] (Run $silk '-Remove')
    Same 'or -Remove at once' "$(State) $(Gone)" "$before $nothing"
    [void] (Run $silk)
    $held = [IO.File]::Open($light, 'Open', 'Read', 'None')
    try { Same 'an old picture that is held keeps nobody from the next design' "$((Run $lumen).Code) $(Now)" "0 $light2" } finally { $held.Dispose() }
    [void] (Run $lumen)
    Same 'and goes with the next run' (Test-Path -LiteralPath $light) $false
    [void] (Run $silk)
    $held = [IO.File]::Open($dark, 'Open', 'Read', 'None')
    $kept = Join-Path $folder 'windows.ps1'     # what Settings, Apps runs, when the archive is gone
    try { $did = Run $kept '-Remove'; Same 'one that cannot go is named' ($did.Code -ne 0 -and ($did.Said -replace '\s+', '') -match 'Anotherprogramholds.*dark\.jpgin') $true } finally { $held.Dispose() }
    Same 'the wallpaper is back already' (State) $before
    Same 'Settings can still take the rest away' "$(Test-Path -LiteralPath $apps) $((Run $kept '-Remove').Code)" 'True 0'
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'A picture of the person that is gone'
    $gone = Fresh @{ WallPaper = 'String', "$place\lost.jpg" }
    $did = Run $silk
    Same 'it could not come back, so it is refused' "$($did.Code -ne 0) $(($did.Said -replace '\s+', ' ') -match 'not in its place any more') $(Gone)" "True True $nothing"
    Same 'and stays' (State) $gone
    Set-Content -LiteralPath "$place\lost.jpg" -Value 'here'
    [void] (Run $silk); Remove-Item -LiteralPath "$place\lost.jpg"
    $did = Run $silk '-Remove'
    Same 'one that goes later is named' "$($did.Code) $(($did.Said -replace '\s+', ' ') -match 'lost.jpg, and that file is gone')" '0 True'
    Same 'and nothing is left' "$(State) $(Gone)" "$gone $nothing"
    $before = Fresh $usual
    Same 'nothing to remove is no fault' (Run $silk '-Remove').Code 0
    Same 'and changes nothing' (State) $before
}
finally {
    foreach ($left in @($one, $two)) { if ($left -and -not $left.HasExited) { $left.Kill(); $script:faults++; '  WRONG: a program was left' } }
    if (Test-Path -LiteralPath $branch) { Remove-Item -LiteralPath $branch -Recurse }
    if (Test-Path -LiteralPath $place) { Remove-Item -LiteralPath $place -Recurse -Force }
}
"$($script:faults) faults"
exit [Math]::Min($script:faults, 1)
