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
function Shown { $now = Now; if ($now -like "$folder\*") { Get-Content -LiteralPath $now -Raw } else { $now } }     # what our picture of now says, or the place of another one
function Kept { @(Get-ChildItem -LiteralPath $folder -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object { if ($_.Name -eq 'windows.ps1' -and $_.Length -gt 100) { 'program' } else { Get-Content -LiteralPath $_.FullName -Raw } } | Sort-Object) -join ', ' }
function Installed { @(Get-ChildItem -LiteralPath $folder -Recurse -Filter windows.ps1)[0].FullName }
function Settings { $said = cmd /c "$((Get-ItemProperty -LiteralPath $apps).UninstallString) 2>&1"; [pscustomobject] @{ Code = $LASTEXITCODE; Said = $said -join ' ' } }     # what Settings, Apps runs
function Line($file, $more) { "-NoProfile -ExecutionPolicy Bypass -File `"$file`" -Root `"$branch\`" -Folder `"$folder`" $more" }     # the last \ of a word in quotes is written twice
function Run($file, $more = '') {
    $said = Join-Path $place 'said'
    $done = Start-Process powershell.exe (Line $file $more) -Wait -PassThru -NoNewWindow -RedirectStandardOutput $said -RedirectStandardError "$said.error"
    [pscustomobject] @{ Code = $done.ExitCode; Said = (Get-Content -LiteralPath $said, "$said.error" -Raw) -join '' }
}
function Watch { Start-Process powershell.exe (Line (Installed) '-Watch') -PassThru -NoNewWindow }
function Until($what, [scriptblock] $true_) {
    for ($turn = 0; $turn -lt 150 -and -not (& $true_); $turn++) { Start-Sleep -Milliseconds 200 }
    Same $what ([bool] (& $true_)) $true
}
function State { foreach ($value in (Get-Item -LiteralPath $desktop).GetValueNames() | Sort-Object) { "$value $((Get-Item -LiteralPath $desktop).GetValueKind($value)) $((Get-Item -LiteralPath $desktop).GetValue($value, $null, 'DoNotExpandEnvironmentNames') -join ',')" } }
function Now { (Get-ItemProperty -LiteralPath $desktop).WallPaper }
function Colour($light) { Set-ItemProperty -LiteralPath $colours -Name AppsUseLightTheme -Value $light -Type DWord }
function Fresh([hashtable] $values = @{}) {
    foreach ($left in $branch, $folder) { if (Test-Path -LiteralPath $left) { Remove-Item -LiteralPath $left -Recurse } }     # each case on its own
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
    $light, $dark, $light2, $dark2 = 'silk by light', 'silk by dark', 'lumen by light', 'lumen by dark'
    $folded = @{ WallPaper = 'ExpandString', '%IMPOSSIBLE_TEST%\cow.jpg'; WallpaperStyle = 'String', '6' }

    'What was there comes back, with its kind or its absence'
    foreach ($case in $usual, @{ WallPaper = 'ExpandString', '%IMPOSSIBLE_TEST%\cow.jpg'; WallpaperStyle = 'String', '10' }, @{ WallPaper = 'String', '' }, @{}) {
        $before = Fresh $case
        $did = Run $silk
        Same 'it says which design is there' ($did.Said -match '^Silk is your wallpaper' -and $did.Code -eq 0) $true
        Same 'the light picture' (Shown) $light
        Same 'the start at sign-in' ((Get-ItemProperty -LiteralPath $start).'Impossible Wallpapers' -match '-Watch$') $true
        Same 'removed in Settings' (Settings).Code 0
        Same 'as before' (State) $before
        Same 'nothing is left' (Gone) $nothing
    }

    'Two designs, one after the other'
    $before = Fresh $usual
    [void] (Run $silk); Colour 0; [void] (Run $lumen)
    Same 'the dark one of the second' (Shown) $dark2
    Same 'and the first is gone' (Kept) "$dark2, $light2, program"
    [void] (Run (Installed) '-Remove')     # the copy that stays when the archive is gone
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'The program that changes them'
    $before = Fresh $usual
    [void] (Run $silk); Colour 0
    $one = Watch
    Until 'a colour that changed before the start is caught up' { (Shown) -eq $dark }
    Colour 1; Until 'then light' { (Shown) -eq $light }
    Colour 0; Until 'then dark' { (Shown) -eq $dark }
    $two = Watch
    Same 'a second one ends at once' $two.WaitForExit(20000) $true
    Same 'and the first one goes on' $one.HasExited $false
    [void] (Run $lumen)
    Same 'another design ends it, so that no old one runs' $one.WaitForExit(5000) $true
    $one = Watch
    Colour 1; Until 'the new one works' { (Shown) -eq $light2 }
    [void] (Run $silk '-Remove')
    Same '-Remove ends it' $one.WaitForExit(5000) $true
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'A picture that is gone when the colour changes'
    Colour 1; [void] (Run $silk); $day = Now; $night = $day -replace 'light\.jpg$', 'dark.jpg'
    Rename-Item -LiteralPath $night -NewName 'away.jpg'
    $one = Watch
    Start-Sleep 2; Colour 0; Start-Sleep 4
    Same 'what is shown stays, and the program too' "$((Now) -eq $day) $($one.HasExited)" 'True False'
    Same 'it is said' (Get-ItemProperty -LiteralPath $own).Said 1
    Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value 10; Start-Sleep 3
    Same 'once' (Get-ItemProperty -LiteralPath $own).Said 1
    Rename-Item -LiteralPath (Join-Path (Split-Path $day) 'away.jpg') -NewName 'dark.jpg'
    Colour 1; Start-Sleep 1; Colour 0; Until 'and it changes when the picture is there again' { (Shown) -eq $dark }
    Remove-Item -LiteralPath $day; Colour 1; Start-Sleep 3
    Same 'the next one that is gone is said again' (Get-ItemProperty -LiteralPath $own).Said 2
    [void] (Run $silk); Same 'the archive makes it whole' (Test-Path -LiteralPath (Now)) $true
    [void] (Run $silk '-Remove'); Same 'and all is as before' "$(State) $(Gone)" "$before $nothing"
    Colour 1

    'A program that is only starting when it is ended'
    foreach ($wait in 0, 300, 600, 900, 1200) {
        [void] (Run $silk)
        $one = Watch; Start-Sleep -Milliseconds $wait
        $did = Run $lumen
        Same "after $wait ms, the next design is there" "$($did.Code) $((Shown) -in $light2, $dark2)" '0 True'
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

    'A wallpaper that is chosen while the program changes its own'
    [void] (Fresh $usual); $slow = Pack 'slow'; $all_ = Get-Content -LiteralPath $source -Raw
    $line = '        $next = Get-Picture (Split-Path $now)'
    Same 'the line is found' $all_.Contains($line) $true
    Set-Content -LiteralPath $slow -Value $all_.Replace($line, "$line; if (`$next -like '*dark.jpg') { Start-Sleep 4 }") -NoNewline
    [void] (Run $slow); $one = Watch; Start-Sleep 3
    Colour 0; Start-Sleep 2; Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value "$place\dog.jpg"
    Same 'ends the program' $one.WaitForExit(20000) $true
    Same 'and stays' (Now) "$place\dog.jpg"
    [void] (Run $slow '-Remove')

    'And one of a folder with the same names, chosen while the program looks whose the wallpaper is'
    [void] (Fresh $usual); $other = New-Item -ItemType Directory -Path (Join-Path $place 'holiday') -Force
    foreach ($mode in 'light', 'dark') { Set-Content -LiteralPath (Join-Path $other "$mode.jpg") -Value mine -NoNewline }
    $line = '        if (-not $now) { Remove-ItemProperty'
    Same 'the line is found' $all_.Contains($line) $true
    Set-Content -LiteralPath $slow -Value $all_.Replace($line, "        if ((Get-Value `$colours 'AppsUseLightTheme') -eq 0) { Start-Sleep 4 }`n$line") -NoNewline
    [void] (Run $slow); $one = Watch; Start-Sleep 3
    Colour 0; Start-Sleep 2; Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value "$other\light.jpg"
    Same 'ends the program' $one.WaitForExit(20000) $true
    Same 'and stays' (Now) "$other\light.jpg"
    [void] (Run $slow '-Remove')

    'A program that starts while another run is at work'
    $before = Fresh $usual; [void] (Run $silk); $old = Installed
    $line = '        $before = Get-Before'
    Same 'the line is found' $all_.Contains($line) $true
    Set-Content -LiteralPath $slow -Value $all_.Replace($line, "$line; Start-Sleep 15") -NoNewline
    $going = Start-Process powershell.exe (Line $slow '-Remove') -PassThru -NoNewWindow
    Start-Sleep 3; Colour 0; $one = Start-Process powershell.exe (Line $old '-Watch') -PassThru -NoNewWindow
    Same 'ends before that run does, and changes nothing' "$($one.WaitForExit(9000)) $($going.HasExited) $(Shown)" "True False $light"
    Same 'that run ends well' $going.WaitForExit(40000) $true
    Same 'as before' (State) $before
    Same 'nothing is left' (Gone) $nothing

    'A run that is killed, before each line that writes something'
    $text = Get-Content -LiteralPath $source -Raw
    $from, $to = $text.IndexOf('if ($Remove) {'), $text.IndexOf('# Nothing is changed before')
    $lines = @([regex]::Matches($text, '(?m)^ *(?![ }#]|catch).*(?:Set-ItemProperty|New-Item|Copy-Item|Move-Item|Remove-|Show-Picture|Stop-Watch).*') | Where-Object { $_.Index -gt $from } | ForEach-Object { [pscustomobject] @{ At = $_.Index; Number = ($text.Substring(0, $_.Index) -split "`n").Count; Back = $_.Index -lt $to; Text = $_.Value.Trim() } })
    $lines = @($lines | Where-Object { $_.Text -notmatch '^(?:Remove-Files \(\$all \||Remove-Folders \$piece$|.*\(\[string\[\]\] \$old\)|")' })     # those of a disk that is full are tried below
    Same 'the lines are found' "$(@($lines | Where-Object { -not $_.Back }).Count -ge 20) $(@($lines | Where-Object Back).Count -ge 10)" 'True True'
    foreach ($line in $lines | Where-Object { -not $_.Back }) {
        $loop = $line.Text -match '^foreach[^{]*\{ ' -and $line.Text -notlike '*|*'     # also between its turns
        foreach ($turn in 1, 2, 3, 5) {
          if ($turn -gt 1 -and -not $loop -and $line.Text -notlike 'if ($value -in*') { break }
          $cut = Pack 'cut'
          $at = if ($turn -gt 1 -and $loop) { $text.IndexOf('{ ', $line.At) + 2 } else { $line.At }
          Set-Content -LiteralPath $cut -Value $text.Insert($at, "if (++`$script:killing -eq $turn) { [Environment]::Exit(9) }`n") -NoNewline
          $ran = $true
          foreach ($over in $false, $true) {
            $where = "line $($line.Number), turn $turn$(if ($over) { ' over another design' })"
            foreach ($then in 'back', 'again') {
                if (-not $ran) { continue }
                $before = Fresh $(if ($then -eq 'back') { $usual } else { $folded })
                if ($over) { [void] (Run $silk); Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value "$place\dog.jpg"; Set-ItemProperty -LiteralPath $desktop -Name WallpaperStyle -Value '2'; $before = State }
                $code = (Run $cut).Code
                if ($code -eq 0 -and $turn -gt 1) { $ran = $false; continue }     # it has no more turns
                Same "$where kills it" $code 9
                if ($then -eq 'again') { Same "$where, then again" "$((Run $lumen).Code) $(Shown)" "0 $light2" }
                [void] $(if ((Get-ItemProperty -LiteralPath $apps -ErrorAction SilentlyContinue).DisplayName) { Settings } else { Run $lumen '-Remove' })
                Same "$where, then $then and back" "$(State) $(Gone)" "$before $nothing"
            }
          }
          if (-not $ran) { break }
        }
    }
    foreach ($line in $lines | Where-Object Back) {
        foreach ($turn in 1, 2, 3) {
            $cut = Pack 'cut'
            Set-Content -LiteralPath $cut -Value $text.Insert($line.At, "if (++`$script:killing -eq $turn) { [Environment]::Exit(9) }`n") -NoNewline
            $where = "back, line $($line.Number), turn $turn"
            $ran = $true
            foreach ($then in 'Settings', 'the archive', 'another design') {
                $before = Fresh $(if ($then -eq 'the archive') { $usual } else { $folded })
                [void] (Run $silk)
                $code = (Run $cut '-Remove').Code
                if ($code -eq 0 -and $turn -gt 1) { $ran = $false; break }     # it has no more turns
                Same "$where kills it" $code 9
                if ($then -eq 'another design') { Same "$where, then $then" "$((Run $lumen).Code) $(Shown)" "0 $light2" }
                [void] $(if ($then -ne 'the archive' -and (Get-ItemProperty -LiteralPath $apps -ErrorAction SilentlyContinue).DisplayName) { Settings } else { Run $silk '-Remove' })
                Same "$where, then $then, and all is as before" "$(State) $(Gone)" "$before $nothing"
            }
            if (-not $ran) { break }
        }
    }

    'A run that is killed inside the copy of the program'
    $copy = [regex]::Match($text, '(?m)^ *Copy-Item -LiteralPath \$PSCommandPath -Destination (.+)$')
    Same 'the copy is found' $copy.Success $true
    foreach ($part in 0, 40, 9000, 15000) {     # nothing of it, its first line, half, nearly all
        $cut = Pack 'cut'
        Set-Content -LiteralPath $cut -NoNewline -Value $text.Remove($copy.Index, $copy.Length).Insert($copy.Index, "[IO.File]::WriteAllText($($copy.Groups[1].Value.Trim()), [IO.File]::ReadAllText(`$PSCommandPath).Substring(0, $part)); [Environment]::Exit(9)")
        foreach ($then in 'Settings', 'another design') {
            $before = Fresh $usual
            [void] (Run $silk)
            Same "after $part characters" (Run $cut).Code 9
            if ($then -eq 'another design') { Same 'another design is there' "$((Run $lumen).Code) $(Shown)" "0 $light2" }
            Same "then $then, and all is as before" "$((Settings).Code) $(State) $(Gone)" "0 $before $nothing"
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
    $before = Fresh $usual
    [void] (New-Item -ItemType Directory -Path $folder -Force)
    $theirs = 'windows.ps1', 'light.jpg', 'silk-light.jpg.new', 'holiday-deadbeef-light.jpg'
    foreach ($file in $theirs) { Set-Content -LiteralPath (Join-Path $folder $file) -Value 'mine' -NoNewline }
    [void] (Run $silk); Set-Content -LiteralPath (Join-Path (Split-Path (Now)) 'holiday-deadbeef-light.jpg') -Value 'mine' -NoNewline     # also in the folder that we made
    [void] (Run $lumen); [void] (Run $silk)
    Same 'removed' (Settings).Code 0
    Same 'they outlive three runs and the way back' "$(Kept) $(State)" "mine, mine, mine, mine, mine $before"
    [void] (Run $silk); Set-ItemProperty -LiteralPath $desktop -Name WallPaper -Value (Join-Path $folder 'light.jpg'); [void] (Run $silk '-Remove')
    Same 'a picture of the person in our folder stays the wallpaper' (Now) (Join-Path $folder 'light.jpg')
    Remove-Item -LiteralPath $folder -Recurse; $before = Fresh $usual

    'A disk that is full, and a file that another program holds'
    foreach ($at in "foreach (`$mode in 'light', 'dark') { Copy-Item", '    Copy-Item -LiteralPath $PSCommandPath') {
        foreach ($first in $false, $true) {
            $before = Fresh $usual
            if ($first) { [void] (Run $silk) }
            $was = "$(State) $(Kept)"
            $full = Pack 'full'
            $stop = $text.Replace($at, $(if ($at -like 'foreach*') { "foreach (`$mode in 'light', 'dark') { if (`$mode -eq 'dark') { throw 'There is not enough space on the disk.' }; Copy-Item" } else { "    throw 'There is not enough space on the disk.'`n$at" }))
            Same 'the place is found' ($stop -ne $text) $true
            Set-Content -LiteralPath $full -Value $stop -NoNewline
            $did = Run $full
            Same 'it says so' "$($did.Code -ne 0) $(($did.Said -replace '\s+', ' ') -match 'your wallpaper is as it was. There is not enough space')" 'True True'
            Same 'what was there is whole' "$(State) $(Kept)" $was
            Same 'the next run ends well' "$((Run $lumen).Code) $(Shown)" "0 $light2"
            Same 'and back' "$((Settings).Code) $(State) $(Gone)" "0 $before $nothing"
        }
    }
    $full = Pack 'full'     # the first picture is there and held when the disk is full
    Set-Content -LiteralPath $full -NoNewline -Value $text.Replace("foreach (`$mode in 'light', 'dark') { Copy-Item", "foreach (`$mode in 'light', 'dark') { if (`$mode -eq 'dark') { `$hold = [IO.File]::Open((Join-Path `$piece 'light.jpg'), 'Open', 'Read', 'None'); throw 'There is not enough space on the disk.' }; Copy-Item")
    Same 'a picture that is held when the disk is full' "$((Run $full).Code) $(Kept)" '1 full by light'
    Same 'goes with the next way back' "$((Run $silk '-Remove').Code) $(State) $(Gone)" "0 $before $nothing"
    [void] (Run $silk)
    $old = Now
    $held = [IO.File]::Open($old, 'Open', 'Read', 'None')
    try { Same 'an old picture that is held keeps nobody from the next design' "$((Run $lumen).Code) $(Shown)" "0 $light2" } finally { $held.Dispose() }
    Same 'it is still there' (Test-Path -LiteralPath $old) $true
    [void] (Run $lumen)
    Same 'and goes with the next run' (Kept) "$dark2, $light2, program"
    $held = [IO.File]::Open((Now), 'Open', 'Read', 'None')
    try { $did = Settings; Same 'one that cannot go is named' "$($did.Code -ne 0) $(($did.Said -replace '\s+', '') -match 'Anotherprogramholds.*light\.jpg')" 'True True' } finally { $held.Dispose() }
    Same 'the wallpaper is back already' (State) $before
    Same 'Settings can still take the rest away' (Settings).Code 0
    Same 'and nothing is left' "$(State) $(Gone)" "$before $nothing"
    [void] (Run $silk); Remove-Item -LiteralPath (Installed)
    Same 'Settings throws nothing away when only the program is missing' "$((Settings).Code) $(Shown) $(Test-Path -LiteralPath $own)" "1 $light True"
    [void] (Run $silk '-Remove')
    Same 'and the archive takes it away' "$(State) $(Gone)" "$before $nothing"
    [void] (Run $silk); Remove-Item -LiteralPath $folder -Recurse
    Same 'nor when the whole folder is' "$((Settings).Code) $(Test-Path -LiteralPath $own)" '1 True'
    [void] (Run $silk '-Remove')
    Same 'and the archive brings the wallpaper back' "$(State) $(Gone)" "$before $nothing"
    [void] (Run $silk); $old = Installed
    foreach ($share in 'Read', 'None') {     # another program reads it and lets nobody delete it, or not even read it
    if ($share -eq 'None') { [void] (Run $silk); $old = Installed }
    $held = [IO.File]::Open($old, 'Open', 'Read', $share)
    try {
        Same 'an old program that is held keeps nobody from the next design' "$((Run $lumen).Code) $(Shown) $(Test-Path -LiteralPath $old)" "0 $light2 True"
        Same 'it is named on the way back' "$((Settings).Code) $(Test-Path -LiteralPath $old)" '1 True'
    } finally { $held.Dispose() }
    Same 'the wallpaper is back all the same' (State) $before
    Same 'and Settings ends it' "$((Settings).Code) $(State) $(Gone)" "0 $before $nothing"
    }
    [void] (Run $silk); $piece = Split-Path (Now); Set-Content -LiteralPath (Join-Path $piece 'holiday.jpg') -Value 'mine' -NoNewline
    $cut = Pack 'cut'
    Set-Content -LiteralPath $cut -Value $text.Insert($text.IndexOf('    Remove-Folders (@(Get-Pieces)'), "[Environment]::Exit(9)`n") -NoNewline
    Same 'killed right after the program is gone' "$((Run $cut '-Remove').Code) $(Test-Path -LiteralPath (Join-Path $piece 'windows.ps1'))" '9 False'
    Same 'Settings ends that too, with a file of the person in our folder' "$((Settings).Code) $(State) $(Kept) $(Test-Path -LiteralPath $own) $(Test-Path -LiteralPath $apps)" "0 $before mine False False"
    $before = Fresh $usual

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
