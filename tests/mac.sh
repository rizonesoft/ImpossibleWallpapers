#!/bin/bash
# The .heic for macOS, as a wallpaper on the Mac of a workflow: bash tests/mac.sh <folder of a release> <folder for pictures>
# It changes the wallpaper and the appearance of the computer it runs on, so it asks for GitHub's.
set -eu
[ "${GITHUB_ACTIONS:-}" = true ] || { echo 'It changes the wallpaper of this Mac, so it runs on the one of GitHub only.' >&2; exit 1; }
release=$1 out=$2 here=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$out"; faults=0
version=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["version"])' "$here/family.json")
same() { if [ "$2" = "$3" ]; then echo "  right: $1"; else echo "  WRONG: $1: has '$2', wanted '$3'"; faults=$((faults + 1)); fi; }
work=$(mktemp -d)
cat >"$work/wall.swift" <<'S'
import AppKit
let words = CommandLine.arguments
func small(_ image: CGImage) -> [Int] {     // the picture as a screen of this shape shows it, 32 x 18, and of that the middle rows, where no bar and no Dock is
    let screen = NSScreen.main!.frame.size
    let wide = Double(image.width), high = Double(image.height), part = min(wide / screen.width, high / screen.height)
    let cut = CGRect(x: (wide - screen.width * part) / 2, y: (high - screen.height * part) / 2, width: screen.width * part, height: screen.height * part)
    let on = CGContext(data: nil, width: 32, height: 18, bitsPerComponent: 8, bytesPerRow: 128, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    on.interpolationQuality = .high
    on.draw(image.cropping(to: cut)!, in: CGRect(x: 0, y: 0, width: 32, height: 18))
    let all = on.data!.bindMemory(to: UInt8.self, capacity: 128 * 18)
    return (3 ..< 13).flatMap { row in (0 ..< 32).flatMap { column in (0 ..< 3).map { Int(all[row * 128 + column * 4 + $0]) } } }
}
func open(_ path: String) -> CGImage { CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil)!, 0, nil)! }
switch words[1] {
case "press":     // as a hand does: a tile of the Settings takes nothing else
    let at = CGPoint(x: Double(words[2])!, y: Double(words[3])!)
    for kind in [CGEventType.mouseMoved, .leftMouseDown, .leftMouseUp] { CGEvent(mouseEventSource: nil, mouseType: kind, mouseCursorPosition: at, mouseButton: .left)!.post(tap: .cghidEventTap); usleep(150_000) }
case "mark":
    let file = CGImageSourceCreateWithURL(URL(fileURLWithPath: words[2]) as CFURL, nil)!
    let mark = CGImageMetadataCopyTagWithPath(CGImageSourceCopyMetadataAtIndex(file, 0, nil)!, nil, "apple_desktop:apr" as CFString).flatMap { CGImageMetadataTagCopyValue($0) as? String } ?? ""
    let said = try PropertyListSerialization.propertyList(from: Data(base64Encoded: mark)!, format: nil) as! [String: Int]
    print(CGImageSourceGetCount(file), CGImageSourceGetPrimaryImageIndex(file), "light", said["l"]!, "dark", said["d"]!)
default:     // which <picture of the screen> <light> <dark>
    let seen = small(open(words[2]))
    let far = words[3...].map { path in zip(seen, small(open(path))).map { abs($0 - $1) }.reduce(0, +) / seen.count }
    print(far.min()! >= 12 ? "neither \(far)" : far[0] < far[1] ? "light" : "dark")
}
S
swiftc "$work/wall.swift" -o "$work/wall"; wall=$work/wall
dark() { osascript -e "tell application \"System Events\" to tell appearance preferences to set dark mode to $1"; }
seen() { screencapture -x "$out/$1.png"; "$wall" which "$out/$1.png" "$2" "$3"; }
shows() { for _ in $(seq 30); do sleep 1; got=$(seen "$1" "$here/wallpapers/$2-light.jpg" "$here/wallpapers/$2-dark.jpg"); [ "$got" = "$3" ] && break; done; same "$4" "$got" "$3"; }

# System Settings, Wallpaper, by hand as docs/use.md says. Places are counted from a heading or a button, because the tiles have no names.
new=$([ "$(sw_vers -productVersion | cut -d. -f1)" -ge 26 ] && echo yes || echo)
pane="group 1 of group $([ "$new" ] && echo 3 || echo 2) of splitter group 1 of group 1 of window 1"
list="(first scroll area of $pane whose description is \"Wallpapers\")"; [ "$new" ] || list="UI element 1 of $list"
ui() { osascript -e 'tell application "System Events" to tell process "System Settings"' -e "$1" -e 'end tell'; }
settings() { open 'x-apple.systempreferences:com.apple.Wallpaper-Settings.extension'; for _ in $(seq 20); do sleep 1; ui "get position of $(heading 'Dynamic Wallpapers')" >/dev/null 2>&1 && break; done; sleep 3; }
heading() { echo "(first static text of $list whose value is \"$1\")"; }
press() { at=$(ui "get position of $1" | tr -d ' '); "$wall" press $((${at%,*} + $2)) $((${at#*,} + $3)); sleep 2; }     # so far to the right of it, and so far below
chosen() {     # the wallpaper of now by its name: the first words beside its picture. The picture itself says less, because one of Apple changes with the sun.
    ui "set all_ to entire contents of $pane
    repeat with n from 1 to count of all_
        set one to item n of all_
        if ((class of one) as text) is \"static text\" then return (value of one) as text
    end repeat"
}
close() { screencapture -x "$out/$1-settings.png"; killall 'System Settings'; sleep 2; }
apple() { settings; [ "$new" ] && far=170 || far=50; press "$(heading 'Dynamic Wallpapers')" $far 60; sleep 3; name=$(chosen); close "$1"; }     # Sequoia, which both have
add() {     # Add Photo, Choose, the file
    settings
    if [ "$new" ]; then press "$(heading 'Your Photos')" 50 60; ui 'key code 126' >/dev/null; else press "pop up button \"Add Photo\" of scroll area 1 of $pane" 30 8; fi     # up: from below to "Choose Folder", which the older one has not
    ui 'key code 126' >/dev/null; ui 'key code 36' >/dev/null; sleep 3
    ui 'keystroke "g" using {command down, shift down}' >/dev/null; sleep 2; ui "keystroke \"$1\"" >/dev/null; sleep 1
    ui 'key code 36' >/dev/null; sleep 2; ui 'key code 36' >/dev/null; sleep 4
}
tile() { settings; [ "$1" = 1 ] && far=50 || far=160; if [ "$new" ]; then press "$(heading 'Your Photos')" 280 60; else press "$(heading 'Dynamic Wallpapers')" $far -60; fi; sleep 3; }     # the newest one: behind the one that shows them all in turn, which is there from two on

sw_vers -productVersion
for file in "$release"/*-mac-"$version".heic; do same "the mark of $(basename "$file")" "$("$wall" mark "$file")" '2 0 light 0 dark 1'; done
dark false; apple start; same 'the wallpaper from before' "$name" Sequoia; count=0
ours=$HOME/Pictures/impossible-wallpapers; mkdir "$ours"     # a folder that is there already is not ours, and ends this
for design in $(python3 -c 'import json, sys; print(*(p["id"] for p in json.load(open(sys.argv[1]))["pairs"]))' "$here/manifest.json"); do
    cp "$release/impossible-wallpapers-$design-mac-$version.heic" "$ours/$design.heic"; count=$((count + 1))
    add "$ours/$design.heic"; close "$design"
    if [ "$(seen "$design-light" "$here/wallpapers/$design-light.jpg" "$here/wallpapers/$design-dark.jpg")" != light ]; then echo "  $design is in the list and not chosen: its tile is pressed"; tile $count; close "$design"; fi
    shows "$design-light" $design light "$design, added in the Settings, in the light appearance"
    dark true; shows "$design-dark" $design dark "$design, in the dark appearance"
    dark false; shows "$design-again" $design light "$design, and light again"
done
apple back; same 'the wallpaper from before, chosen again' "$name" Sequoia
ours() { seen "$1" "$here/wallpapers/$design-light.jpg" "$here/wallpapers/$design-dark.jpg" | cut -d' ' -f1; }     # the last design is not seen any more
same 'and it is on the desktop' "$(ours before)" neither
rm -r "$HOME/Pictures/impossible-wallpapers"; sleep 2
settings; same 'it stays when the files are gone' "$(chosen)" Sequoia; close gone
same 'also on the desktop' "$(ours gone)" neither
echo "$faults faults"; [ "$faults" = 0 ]
