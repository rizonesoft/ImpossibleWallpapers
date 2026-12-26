new=$([ "$(sw_vers -productVersion | cut -d. -f1)" -ge 26 ] && echo yes || echo)
pane="group 1 of group $([ "$new" ] && echo 3 || echo 2) of splitter group 1 of group 1 of window 1"
open 'x-apple.systempreferences:com.apple.Wallpaper-Settings.extension'; sleep 12
osascript <<A 2>&1 | head -60
tell application "System Events" to tell process "System Settings"
  set out to ""
  set all_ to entire contents of $pane
  repeat with i from 1 to count of all_
    if i > 45 then exit repeat
    set one to item i of all_
    set v to "-"
    set d to "-"
    set n to "-"
    try
      set v to (value of one) as text
    end try
    try
      set d to (description of one) as text
    end try
    try
      set n to (name of one) as text
    end try
    set out to out & i & " | " & ((class of one) as text) & " | " & v & " | " & d & " | " & n & linefeed
  end repeat
  return out
end tell
A
