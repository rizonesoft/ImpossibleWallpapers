@echo off
if exist "%~dp0windows.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows.ps1" -Remove
) else (
    echo Unpack the whole archive first: right-click the ZIP, "Extract all". Then open Remove.cmd in the folder it makes.
)
pause
