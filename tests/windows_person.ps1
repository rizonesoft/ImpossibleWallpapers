<#
tests/windows.ps1 as a person without administrator rights, on the Windows of a workflow. It makes an account, so it asks for GitHub's.
#>
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') { throw 'It makes an account on this computer, so it runs on the one of GitHub only.' }
$place = Join-Path $env:PUBLIC 'impossible-test'
foreach ($name in 'tests\windows.ps1', 'install\windows.ps1') {
    [void] (New-Item -ItemType Directory -Path (Split-Path (Join-Path $place $name)) -Force)
    Copy-Item -LiteralPath (Join-Path (Split-Path $PSScriptRoot) $name) -Destination (Join-Path $place $name)
}
$word = ConvertTo-SecureString ("Aa1!" + [Guid]::NewGuid().ToString('N')) -AsPlainText -Force     # known to this run alone
[void] (New-LocalUser -Name person -Password $word)
Add-LocalGroupMember -SID S-1-5-32-545 -Member person
$who = New-Object Management.Automation.PSCredential 'person', $word
$line = "-NoProfile -ExecutionPolicy Bypass -Command `"([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators'); & '$place\tests\windows.ps1'; exit `$LASTEXITCODE`""
$done = Start-Process powershell.exe $line -Credential $who -LoadUserProfile -WorkingDirectory $place -Wait -PassThru -NoNewWindow -RedirectStandardOutput "$place\said" -RedirectStandardError "$place\error"
$said = @(Get-Content "$place\said"); $said; Get-Content "$place\error"
if ($said[0] -ne 'False') { throw 'This was an administrator.' }
exit $done.ExitCode
