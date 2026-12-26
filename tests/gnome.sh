#!/bin/bash
# The ZIP for GNOME, used as docs/use.md says, by a person without rights, on a desktop without a screen. Inside the container of tests/gnome.Dockerfile:
#
#     docker run --rm --cpus 1 -v <repository>:/it:ro -v <folder of a release>:/release:ro -v <empty folder>:/out <image> bash /it/tests/gnome.sh
#
# /out gets a picture of each desktop.
set -eu
if [ "$(id -u)" = 0 ]; then
    mkdir -p /tmp/.X11-unix /run/dbus; chmod 1777 /tmp/.X11-unix; dbus-daemon --system --fork; rm -rf /run/systemd/seats; chmod 777 /out
    install -d -o person -m 700 /tmp/run
    exec setpriv --reuid=person --regid=person --clear-groups env HOME=/home/person XDG_RUNTIME_DIR=/tmp/run XDG_CURRENT_DESKTOP=GNOME LIBGL_ALWAYS_SOFTWARE=1 dbus-run-session bash "$0" inside
fi
cd; faults=0
same() { if [ "$2" = "$3" ]; then echo "  right: $1"; else echo "  WRONG: $1: has '$2', wanted '$3'"; faults=$((faults + 1)); fi; }
key() { gsettings get org.gnome.desktop.background "$1"; }
state() { for k in picture-uri picture-uri-dark picture-options; do key $k; done; }
left() { find .local/share/backgrounds .local/share/gnome-background-properties -type f 2>/dev/null | wc -l; }
shot() { sleep "${2:-4}"; gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell/Screenshot --method org.gnome.Shell.Screenshot.Screenshot false false "/out/$1.png" >/dev/null; }
style() { gsettings set org.gnome.desktop.interface color-scheme "$1"; }
# which of the pictures of a design is behind the desktop: compared at 32 x 18 in the lower half, where no bar and no window is
is() { python3 - "/out/$1.png" "$2" "$3" <<'P'
import sys
from PIL import Image, ImageOps
shot, folder, design = sys.argv[1:]
small = lambda i: list(i.convert("RGB").resize((32, 18), Image.Resampling.BOX).crop((0, 9, 32, 18)).getdata())
seen = Image.open(shot)
far = lambda a, b: sum(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q)) / len(a) / 3
how = {m: far(small(seen), small(ImageOps.fit(Image.open(f"{folder}/{design}-{m}.jpg"), seen.size))) for m in ("light", "dark")}
best = min(how, key=how.get)
print(best if how[best] < 8 else f"neither {how}")
P
}
version=$(python3 -c 'import json; print(json.load(open("/it/family.json"))["version"])')
gnome-shell --version
for design in lumen two silk; do mkdir -p "$design"; [ $design = two ] || unzip -q "/release/impossible-wallpapers-$design-gnome-$version.zip" -d "$design"; done

(gnome-shell --headless --no-x11 --unsafe-mode --virtual-monitor 1280x720 >/tmp/shell.log 2>&1 &)
hidden() { gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.gnome.Shell.Eval 'Main.overview.hide(); Main.overview.visible' 2>/dev/null; }
for _ in $(seq 60); do [ "$(hidden)" = "(true, 'false')" ] && break; sleep 1; done     # it starts with the overview
gsettings set org.gnome.desktop.interface toolkit-accessibility true
gsettings set org.gnome.desktop.background picture-uri "'file:///home/person/my light.jpg'"; gsettings set org.gnome.desktop.background picture-uri-dark "'file:///home/person/my dark.jpg'"; gsettings set org.gnome.desktop.background picture-options "'centered'"
before=$(state)

echo 'One design, by day and by night'
(cd lumen && sh gnome.sh)
shot light 6; same 'light in the light style' "$(is light lumen lumen)" light
style prefer-dark; shot dark; same 'dark in the dark style' "$(is dark lumen lumen)" dark
style default; shot again; same 'and light again' "$(is again lumen lumen)" light

echo 'The Settings'
(WAYLAND_DISPLAY=wayland-0 gnome-control-center background >/tmp/settings.log 2>&1 &)
listed=
for _ in $(seq 40); do
    listed=$(python3 - <<'P'
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def names(at):
    yield at.get_name()
    for n in range(at.get_child_count()):
        if below := at.get_child_at_index(n):
            yield from names(below)
top = Atspi.get_desktop(0)
print("yes" if any(name == "Lumen" for n in range(top.get_child_count()) if (app := top.get_child_at_index(n)) for name in names(app)) else "no")
P
    ) || true
    [ "$listed" = yes ] && break; sleep 2
done
shot settings 2; same 'they list Lumen by its name' "$listed" yes
pkill -f gnome-control-center || true

echo 'Another design, and back'
(cd silk && sh gnome.sh)
shot silk 6; same 'the second is shown' "$(is silk silk silk)" light
(cd silk && sh gnome.sh --remove)
same 'both backgrounds from before' "$(state)" "$before"
same 'no file is left' "$(left)" 0
(cd silk && sh gnome.sh --remove); same 'removed twice' "$(state)" "$before"
gsettings reset-recursively org.gnome.desktop.background; plain=$(state)
(cd lumen && sh gnome.sh >/dev/null && sh gnome.sh --remove >/dev/null); same 'the background of the system' "$(state)" "$plain"

echo 'A background that is chosen later'
(cd lumen && sh gnome.sh >/dev/null); gsettings set org.gnome.desktop.background picture-uri "'file:///later.jpg'"; gsettings set org.gnome.desktop.background picture-uri-dark "'file:///later.jpg'"; later=$(state)
(cd lumen && sh gnome.sh --remove); same 'it stays' "$(state)" "$later"; same 'no file is left' "$(left)" 0

echo 'A run that is killed, at each line that changes something'
cp -r silk cut; steps=$(grep -nE '^ {8,}(cp|mv|for key|rm|if \[ -n|set_)|^ {4}(mkdir|mv|set_|cat >)' silk/gnome.sh | cut -d: -f1)
[ "$(echo "$steps" | wc -l)" -ge 10 ] || { echo '  WRONG: the steps are not found'; faults=$((faults + 1)); }
for step in $steps; do for turn in 1 2 3; do
    awk -v n="$step" -v t="$turn" 'NR == n { print "turn=$((${turn:-0} + 1)); [ $turn != " t " ] || exit 9" } { print }' silk/gnome.sh >cut/gnome.sh
    gsettings set org.gnome.desktop.background picture-uri "'file:///home/person/my light.jpg'"; gsettings set org.gnome.desktop.background picture-uri-dark "'file:///home/person/my dark.jpg'"; gsettings set org.gnome.desktop.background picture-options "'centered'"
    code=0; (cd cut && sh gnome.sh >/dev/null) || code=$?
    if [ $code = 0 ]; then (cd cut && sh gnome.sh --remove >/dev/null) || code=$?; [ $code = 0 ] || (cd cut && [ $code = 9 ]); fi
    if [ $code = 9 ]; then
        [ $((turn % 2)) = 1 ] || (cd silk && sh gnome.sh >/dev/null)
        (cd silk && sh gnome.sh --remove >/dev/null)
    fi
    [ "$(state) $(left)" = "$before 0" ] || { echo "  WRONG: killed at line $step, turn $turn: $(state) $(left)"; faults=$((faults + 1)); }
done; done
echo "  $(echo "$steps" | wc -l) lines, three turns each"

echo 'What it refuses'
rm -r cut/*.jpg; cp silk/silk-light.jpg cut/; cp silk/gnome.sh cut/
said=$(cd cut && sh gnome.sh 2>&1) && code=0 || code=$?
same 'half an archive' "$code $(echo "$said" | grep -c 'Unpack the whole archive first')" '1 1'; same 'nothing changed' "$(state) $(left)" "$before 0"
echo "$faults faults"; [ "$faults" = 0 ]
