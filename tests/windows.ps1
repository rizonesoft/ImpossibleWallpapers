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
    Copy-Item -LiteralPath $source -Destination $to
    Join-Path $to 'windows.ps1'
}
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
function Gone { "own $(Test-Path -LiteralPath $own), new $(Test-Path -LiteralPath "$own.new"), start $(@((Get-Item -LiteralPath $start).GetValueNames()).Count), folder $(Test-Path -LiteralPath $folder)" }
$nothing = 'own False, new False, start 0, folder False'
$light, $dark = (Join-Path $folder 'light.jpg'), (Join-Path $folder 'dark.jpg')
$usual = @{ WallPaper = 'String', 'C:\My pictures\cat.jpg'; WallpaperStyle = 'String', '6'; TileWallpaper = 'String', '1'; Other = 'String', 'x' }

try {
    $silk, $lumen = (Pack 'silk'), (Pack 'lumen')

    'What was there comes back, with its kind or its absence'
    foreach ($case in $usual, @{ WallPaper = 'ExpandString', '%SystemRoot%\web\a.jpg'; WallpaperStyle = 'String', '10' }, @{ WallPaper = 'String', '' }, @{}) {
        $before = Fresh $case
        $did = Run $silk
        Same 'it says which design is there' ($did.Said -match '^Silk is your wallpaper' -and $did.Code -eq 0) $true
        Same 'the light picture' (Now) $light
        Same 'the start at sign-in' ((Get-ItemProperty -LiteralPath $start).'Impossible Wallpapers' -match '-Watch$') $true
        Same 'removed' (Run $silk '-Remove').Code 0
        Same 'as before' (State) $before
        Same 'nothing is left' (Gone) $nothing
    }

    'Two designs, one after the other'
    $before = Fresh $usual
    [void] (Run $silk); Colour 0; [void] (Run $lumen)
    Same 'the dark one of the second' "$(Now) $(Get-Content -LiteralPath $dark -Raw)" "$dark lumen by dark"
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
    Colour 1; Until 'the new one works' { (Now) -eq $light }
    [void] (Run $silk '-Remove')
    Same '-Remove ends it' $one.WaitForExit(5000) $true
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'A wallpaper that is chosen in between'
    [void] (Fresh $usual); [void] (Run $silk)
    $one = Watch
    Start-Sleep 3
    Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value 'C:\dog.jpg'; Colour 0
    Same 'ends the program' $one.WaitForExit(20000) $true
    Same 'stays' (Now) 'C:\dog.jpg'
    Same 'and nothing starts at sign-in' @((Get-Item -LiteralPath $start).GetValueNames()).Count 0
    [void] (Run $silk '-Remove')
    Same 'stays after -Remove' (Now) 'C:\dog.jpg'
    Same 'nothing is left' (Gone) $nothing
    [void] (Run $silk); $mine = 'C:\bird.jpg'; Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value $mine; [void] (Run $lumen); [void] (Run $lumen '-Remove')
    Same 'and is the one that comes back after the next design' (Now) $mine

    'A run that is killed'
    $text = Get-Content -LiteralPath $source -Raw
    $steps = @([regex]::Matches($text, '(?m)^    (?:Rename-Item|if \(Test-Path -LiteralPath \$own\))|^(?:Stop-Watch|\[void\]|foreach \(\$file|Show-Picture|Set-ItemProperty|\$line)') | Where-Object { $_.Index -gt $text.IndexOf('$pictures =') })
    Same 'the steps are found' ($steps.Count -ge 9) $true
    foreach ($step in $steps) {
        $before = Fresh $usual
        $cut = Pack 'cut'
        Set-Content -LiteralPath $cut -Value $text.Insert($step.Index, "[Environment]::Exit(9)`n") -NoNewline
        $where = "line $(($text.Substring(0, $step.Index) -split "`n").Count)"
        Same "$where kills it" (Run $cut).Code 9
        [void] (Run $silk '-Remove')
        Same "$where, then -Remove" (State) $before
        [void] (Run $cut); [void] (Run $silk)
        Same "$where, then again" (Now) $light
        [void] (Run $silk '-Remove')
        Same "$where, then back" (State) $before
        Same "$where, nothing is left" (Gone) $nothing
    }
    $steps = @([regex]::Matches($text, '(?m)^            (?:if \(\$value -in \$before)|^    (?:Stop-Watch|foreach \(\$file|if \(\(Test-Path|Remove-Item)') | Where-Object { $_.Index -gt $text.IndexOf('if ($Remove)') -and $_.Index -lt $text.IndexOf('$pictures =') })
    Same 'the steps back are found' ($steps.Count -ge 5) $true
    foreach ($step in $steps) {
        foreach ($turn in 1, 2, 3) {
            if ($turn -gt 1 -and $text.Substring($step.Index) -notmatch '^ {12}') { continue }     # only the values have more than one turn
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
    foreach ($case in 'a slide show', 'Spotlight', 'a picture for each screen') {
        $before = Fresh ($usual + $(if ($case -like 'a picture*') { @{ TranscodedImageCache_000 = 'Binary', (& $screen 'C:\a.jpg'); TranscodedImageCache_001 = 'Binary', (& $screen 'C:\b.jpg') } } else { @{} }))
        if ($case -notlike 'a picture*') { Set-ItemProperty -LiteralPath $kind -Name BackgroundType -Value $(if ($case -eq 'Spotlight') { 3 } else { 2 }) -Type DWord }
        $did = Run $silk
        Same "$case, with a reason" ($did.Code -ne 0 -and ($did.Said -replace '\s+', ' ') -match 'cannot be brought back') $true
        Same "$case, untouched" (State) $before
        Same "$case, nothing is left" (Gone) $nothing
        Same "$case, with -Force" (Run $silk '-Force').Code 0
        [void] (Run $silk '-Remove')
    }
    $before = Fresh ($usual + @{ TranscodedImageCache_000 = 'Binary', (& $screen 'C:\a.jpg'); TranscodedImageCache_001 = 'Binary', (& $screen 'C:\a.jpg') })
    Same 'one picture on two screens is taken' (Run $silk).Code 0
    [void] (Run $silk '-Remove')
    $before = Fresh $usual
    $half = Pack 'half'; Remove-Item -LiteralPath (Join-Path $place 'half\half-dark.jpg')
    $did = Run $half
    Same 'half an archive, with a reason' ($did.Code -ne 0 -and ($did.Said -replace '\s+', ' ') -match 'Unpack the whole archive first') $true
    [void] (Run $silk)
    $held = [IO.File]::Open($light, 'Open', 'Read', 'None')
    try { Same 'a picture that another program holds is no success' ((Run $lumen).Code -ne 0) $true } finally { $held.Dispose() }
    Same 'and the next run ends well' "$((Run $lumen).Code) $(Get-Content -LiteralPath $light -Raw)" '0 lumen by light'
    [void] (Run $silk '-Remove')
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing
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
