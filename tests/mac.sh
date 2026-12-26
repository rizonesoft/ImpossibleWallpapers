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
case "set": for screen in NSScreen.screens { try NSWorkspace.shared.setDesktopImageURL(URL(fileURLWithPath: words[2]), for: screen, options: [:]) }
case "get": print(NSWorkspace.shared.desktopImageURL(for: NSScreen.main!)!.path)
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
shows() { for _ in $(seq 15); do sleep 2; screencapture -x "$out/$1.png"; got=$("$wall" which "$out/$1.png" "$here/wallpapers/$2-light.jpg" "$here/wallpapers/$2-dark.jpg"); [ "$got" = "$3" ] && break; done; same "$4" "$got" "$3"; }

sw_vers -productVersion
for file in "$release"/*-mac-"$version".heic; do same "the mark of $(basename "$file")" "$("$wall" mark "$file")" '2 0 light 0 dark 1'; done
dark false; before=$("$wall" get); sleep 4; screencapture -x "$out/start.png"
for design in lumen silk; do
    cp "$release/impossible-wallpapers-$design-mac-$version.heic" "$HOME/Pictures/$design.heic"
    "$wall" set "$HOME/Pictures/$design.heic"
    shows "$design-light" $design light "$design, set once, in the light appearance"
    if [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 26 ]; then
        dark true; shows "$design-dark" $design dark 'the dark appearance'
        dark false; shows "$design-again" $design light 'and light again'
    fi
done
"$wall" set "$before"; sleep 4; screencapture -x "$out/before.png"
same 'the wallpaper from before is chosen again' "$("$wall" get)" "$before"
same 'and shown as at the start' "$("$wall" which "$out/before.png" "$out/start.png" "$here/wallpapers/silk-light.jpg")" light     # the first of the two
echo "$faults faults"; [ "$faults" = 0 ]
