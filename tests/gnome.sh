#!/bin/bash
# The ZIP for GNOME, used as docs/use.md says, by a person without rights, on a desktop without a screen. Inside the container of tests/gnome.Dockerfile:
#
#     docker run --rm --cpus 1 --tmpfs /full:size=8m,mode=1777 -v <repository>:/it:ro -v <folder of a release>:/release:ro -v <empty folder>:/out <image> bash /it/tests/gnome.sh
#
# /out gets a picture of each desktop.
set -eu
if [ "$(id -u)" = 0 ]; then
    mkdir -p /tmp/.X11-unix /run/dbus; chmod 1777 /tmp/.X11-unix; dbus-daemon --system --fork; rm -rf /run/systemd/seats; chmod 777 /out
    install -d -o person -m 700 /tmp/run
    exec setpriv --reuid=person --regid=person --clear-groups env HOME=/home/person XDG_RUNTIME_DIR=/tmp/run XDG_CURRENT_DESKTOP=GNOME LIBGL_ALWAYS_SOFTWARE=1 LANG=C.UTF-8 dbus-run-session bash "$0" inside
fi
cd; faults=0
same() { if [ "$2" = "$3" ]; then echo "  right: $1"; else echo "  WRONG: $1: has '$2', wanted '$3'"; faults=$((faults + 1)); fi; }
key() { gsettings get org.gnome.desktop.background "$1"; }
state() { for k in picture-uri picture-uri-dark picture-options; do key $k; done; }
left() { find .local/share/backgrounds .local/share/gnome-background-properties /settings/user.* ! -type d 2>/dev/null | wc -l; }
shot() { [ "${2:-4}" = 0 ] || { bare; sleep "${2:-4}"; bare; }; gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell/Screenshot --method org.gnome.Shell.Screenshot.Screenshot false false "/out/$1.png" >/dev/null; }
style() { gsettings set org.gnome.desktop.interface color-scheme "$1"; }
# which of the originals of a design is behind the desktop: compared at 32 x 18 in the lower half, where no bar and no window is
is() { python3 - "/out/$1.png" /it/wallpapers "$2" <<'P'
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
mkdir -p /home/person/.config; ln -s /settings /home/person/.config/dconf     # a small disk of its own for the settings of GNOME
version=$(python3 -c 'import json; print(json.load(open("/it/family.json"))["version"])')
gnome-shell --version
designs=$(python3 -c 'import json; print(*(p["id"] for p in json.load(open("/it/manifest.json"))["pairs"]))')
for design in $designs; do mkdir -p "$design"; unzip -q "/release/impossible-wallpapers-$design-gnome-$version.zip" -d "$design"; done

(gnome-shell --headless --no-x11 --unsafe-mode --virtual-monitor 1280x720 >/tmp/shell.log 2>&1 &)
hidden() { gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.gnome.Shell.Eval 'Main.overview.hide(); Main.overview.visible' 2>/dev/null; }
bare() { for _ in $(seq 60); do [ "$(hidden)" = "(true, 'false')" ] && return; sleep 1; done; }     # it starts with the overview, on a busy machine late
started() { gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.gnome.Shell.Eval 'Main.layoutManager._startingUp' 2>/dev/null; }
for _ in $(seq 60); do [ "$(started)" = "(true, 'false')" ] && break; sleep 1; done; bare      # hidden before that, a cover stays over all windows and takes each click
gsettings set org.gnome.desktop.interface toolkit-accessibility true
gsettings set org.gnome.desktop.background picture-uri "'file:///home/person/my light.jpg'"; gsettings set org.gnome.desktop.background picture-uri-dark "'file:///home/person/my dark.jpg'"; gsettings set org.gnome.desktop.background picture-options "'centered'"
before=$(state)

echo 'One design, by day and by night'
(cd lumen && sh gnome.sh)
shot light 6; same 'light in the light style' "$(is light lumen)" light
style prefer-dark; shot dark; same 'dark in the dark style' "$(is dark lumen)" dark
style default; shot again; same 'and light again' "$(is again lumen)" light

echo 'The Settings'
settings() {     # <design>: is it in the list of the Settings by its name?
title=$(python3 -c 'import json, sys; print(*(p["title"] for p in json.load(open("/it/manifest.json"))["pairs"] if p["id"] == sys.argv[1]))' "$1")
(WAYLAND_DISPLAY=wayland-0 gnome-control-center background >/tmp/settings.log 2>&1 &)
listed=
for _ in $(seq 40); do
    listed=$(python3 - "$title" <<'P'
import sys
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def names(at):
    yield at.get_name()
    for n in range(at.get_child_count()):
        if below := at.get_child_at_index(n):
            yield from names(below)
top = Atspi.get_desktop(0)
print("yes" if any(name == sys.argv[1] for n in range(top.get_child_count()) if (app := top.get_child_at_index(n)) for name in names(app)) else "no")
P
    ) || true
    [ "$listed" = yes ] && break; sleep 2
done
[ "$1" != lumen ] || shot settings 2
same "they list $title by its name" "$listed" yes
pkill -f gnome-control-center || true
while pgrep -f gnome-control-center >/dev/null; do sleep 0.2; done
}
settings lumen

echo 'Every other design'
for design in $designs; do
    [ "$design" != lumen ] || continue
    (cd "$design" && sh gnome.sh >/dev/null)
    shot "$design-light" 3; same "$design, light" "$(is "$design-light" "$design")" light
    style prefer-dark; shot "$design-dark" 3; same "$design, dark" "$(is "$design-dark" "$design")" dark
    style default; settings "$design"
done

echo 'Without typing: Files'
ask() { gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.gnome.Shell.Eval "$1" >/dev/null 2>&1; }
ask 'const seat = imports.gi.Clutter.get_default_backend().get_default_seat(), kinds = imports.gi.Clutter.InputDeviceType; global.keys = seat.create_virtual_device(kinds.KEYBOARD_DEVICE); global.mouse = seat.create_virtual_device(kinds.POINTER_DEVICE)'
enter() { for down in 1 0; do ask "global.keys.notify_keyval(imports.gi.GLib.get_monotonic_time(), 0xff0d, $down)"; sleep 0.2; done; }
click() {      # <x> <y> <PRIMARY or SECONDARY>
    for x in $(($1 - 9)) "$1"; do ask "global.mouse.notify_absolute_motion(imports.gi.GLib.get_monotonic_time(), $x, $2)"; sleep 1; done
    for how in PRESSED RELEASED; do ask "global.mouse.notify_button(imports.gi.GLib.get_monotonic_time(), imports.gi.Clutter.BUTTON_$3, imports.gi.Clutter.ButtonState.$how)"; sleep 0.2; done; sleep 2
}
click 640 700 PRIMARY; bare      # the first move begins in the corner that opens the overview
files() { nautilus -q >/dev/null 2>&1 || true; (WAYLAND_DISPLAY=wayland-0 nautilus --new-window --select "$1" >/tmp/files.log 2>&1 &); sleep 8; bare; sleep 1; }
until_() { for _ in $(seq 30); do [ "$(eval "$1")" = "$2" ] && break; sleep 1; done; eval "$1"; }
run() {      # <file> <where it stands>: a right click, and "Run as a Program", which is the third line of the menu
    files "$1"; click "$2" 205 SECONDARY; shot "files-$2" 0; click $(($2 + 86)) 293 PRIMARY
}
window() { python3 - "$1" <<'P'
import sys
import time
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi
def texts(at):
    if at.get_role() == Atspi.Role.TERMINAL:
        yield Atspi.Text.get_text(at, 0, -1)
    for n in range(at.get_child_count()):
        if below := at.get_child_at_index(n):
            yield from texts(below)
def seen():
    top = Atspi.get_desktop(0)
    return " ".join(" ".join(t for n in range(top.get_child_count()) if (app := top.get_child_at_index(n)) and "terminal" in (app.get_name() or "").lower() for t in texts(app)).split())
for _ in range(20):      # what the window says that a person sees, in one line, or that it is gone
    try:
        now = seen()
    except gi.repository.GLib.Error:
        now = "?"
    if sys.argv[1] in now if sys.argv[1] else not now:
        print("yes"); break
    time.sleep(1)
else:
    print(now)
P
}
(cd silk && sh gnome.sh >/dev/null); mkdir -p Downloads; cp "/release/impossible-wallpapers-lumen-gnome-$version.zip" Downloads/lumen.zip
files "$PWD/Downloads/lumen.zip"; click 475 205 PRIMARY; enter
same 'it unpacks the ZIP, and both can be run' "$(until_ '[ -x Downloads/lumen/Use.sh ] && [ -x Downloads/lumen/Remove.sh ] && echo yes' yes)" yes
run "$PWD/Downloads/lumen/Use.sh" 814
same 'Use.sh, and Lumen is there' "$(until_ 'key picture-uri | grep -o /lumen-' /lumen-)" /lumen-
shot files-used 3; same 'a window says so' "$(window 'Lumen is your background, light and dark.')" yes
enter; same 'and Enter closes it' "$(window '')" yes; nautilus -q || true
shot files-light 3; same 'light' "$(is files-light lumen)" light
run "$PWD/Downloads/lumen/Remove.sh" 645
same 'Remove.sh, and both are as before all designs' "$(until_ state "$before")" "$before"
same 'a window says so' "$(window 'Impossible Wallpapers is gone from here.')" yes
enter; same 'and Enter closes it' "$(window '')" yes; nautilus -q || true; style default; same 'no file is left' "$(left)" 0
for file in Use.sh Remove.sh; do for part in none empty half; do      # the archive was not unpacked to its end
    rm -rf /home/person/Downloads/part; mkdir Downloads/part; cp "Downloads/lumen/$file" Downloads/part
    case $part in empty) : >Downloads/part/gnome.sh ;; half) head -c 4000 Downloads/lumen/gnome.sh >Downloads/part/gnome.sh ;; esac
    run "$PWD/Downloads/part/$file" 475; same "$file with an installer that is $part says so in a window" "$(window 'Unpack the whole archive first')" yes
    shot "files-part-$part-$file" 0; enter; same 'and Enter closes it' "$(window '') $(state) $(left)" "yes $before 0"; nautilus -q || true
done; done
(cd silk && sh gnome.sh >/dev/null)

echo 'And back'
(cd silk && sh gnome.sh --remove)
same 'both backgrounds from before' "$(state)" "$before"
same 'no file is left' "$(left)" 0
touch '/home/person/my light.jpg' '/home/person/my dark.jpg'
(cd silk && sh gnome.sh >/dev/null); same 'nothing is said about pictures that are there' "$(cd silk && sh gnome.sh --remove)" 'Impossible Wallpapers is gone from here.'
rm '/home/person/my light.jpg'
(cd silk && sh gnome.sh >/dev/null); same 'and one that is gone is named' "$(cd silk && sh gnome.sh --remove | grep -c 'was /home/person/my light.jpg, and that file is gone')" 1
rm '/home/person/my dark.jpg'
(cd silk && sh gnome.sh --remove); same 'removed twice' "$(state)" "$before"
gsettings reset-recursively org.gnome.desktop.background; plain=$(state)
(cd lumen && sh gnome.sh >/dev/null && sh gnome.sh --remove >/dev/null); same 'the background of the system' "$(state)" "$plain"

echo 'A background that is chosen later'
mine() { gsettings set org.gnome.desktop.background picture-uri "'file:///home/person/my light.jpg'"; gsettings set org.gnome.desktop.background picture-uri-dark "'file:///home/person/my dark.jpg'"; gsettings set org.gnome.desktop.background picture-options "'centered'"; }
later() {     # <settings that are changed later, or "none"> <light> <dark> <options> that are there after --remove
    mine; (cd lumen && sh gnome.sh >/dev/null)
    for k in $1; do case $k in none) ;; picture-options) gsettings set org.gnome.desktop.background $k "'stretched'" ;; *) gsettings set org.gnome.desktop.background "$k" "'file:///later.jpg'" ;; esac; done
    [ -z "${5:-}" ] || (cd "$5" && sh gnome.sh >/dev/null)
    (cd lumen && sh gnome.sh --remove >/dev/null)
    same "$1${5:+, then $5}" "$(key picture-uri) $(key picture-uri-dark) $(key picture-options) $(left)" "'file://$2' 'file://$3' '$4' 0"
}
l='/home/person/my light.jpg' d='/home/person/my dark.jpg'
later none "$l" "$d" centered
later picture-uri /later.jpg "$d" zoom
later picture-uri-dark "$l" /later.jpg centered
later picture-options "$l" "$d" stretched
later 'picture-uri picture-uri-dark' /later.jpg /later.jpg zoom
later picture-uri-dark "$l" /later.jpg centered silk
later picture-uri /later.jpg "$d" zoom silk
mkdir -p fake; cat >fake/gsettings <<'F'
#!/bin/sh
echo "$1 $3" >>/tmp/asked; n=$(wc -l </tmp/asked)
/usr/bin/gsettings "$@"; code=$?
[ $n != "$CHOSEN" ] || /usr/bin/gsettings set org.gnome.desktop.background picture-uri "'file:///newer.jpg'"
exit $code
F
chmod +x fake/gsettings
for first in none picture-uri 'the way in'; do lost=0 n=0 told=0; while :; do      # the person chooses right after each question and each order
    n=$((n + 1)); mine; way=--remove
    if [ "$first" = 'the way in' ]; then way=; else (cd lumen && sh gnome.sh >/dev/null); fi
    [ "$first" != picture-uri ] || gsettings set org.gnome.desktop.background picture-uri "'file:///later.jpg'"
    : >/tmp/asked; said=$(cd lumen && CHOSEN=$n PATH=$HOME/fake:$PATH sh gnome.sh $way 2>&1) || true
    asked=$(wc -l </tmp/asked)
    [ "$asked" -ge $n ] || break
    case $said in *'You chose another background'*) told=$((told + 1)); [ "$(key picture-uri) $(key picture-uri-dark) $(key picture-options) $(left)" = "'file:///newer.jpg' 'file://$d' 'centered' 0" ] || { echo "  WRONG: chosen after question $n of $first, and not left alone: $(state) $(left)"; faults=$((faults + 1)); } ;; esac
    (cd lumen && sh gnome.sh --remove >/dev/null)
    [ "$(key picture-uri-dark) $(left)" = "'file://$d' 0" ] || { echo "  WRONG: chosen after question $n, after $first: $(state) $(left)"; faults=$((faults + 1)); }
    if [ "$(key picture-uri)" != "'file:///newer.jpg'" ]; then
        lost=$((lost + 1))      # no program can see it between the last question and the order: GNOME has no order that asks
        [ "$(sed -n "$n,$((n + 1))p" /tmp/asked | tr '\n' ' ')" = 'get picture-uri set picture-uri ' ] || { echo "  WRONG: chosen after question $n, after $first, and gone: $(state)"; faults=$((faults + 1)); }
    fi
done; same "a choice after each of the $((n - 1)) questions stays, after $first" "$([ $n -gt 6 ] && [ $lost -le 1 ] && { [ "$first" != 'the way in' ] || [ $told -ge 2 ]; } && echo yes || echo "$n $lost $told")" yes; done
mine

echo 'A run that is killed, at each line that changes something'
cp -r silk cut; killed=0; steps=$(awk '/^    change\(\)/ { on = 1 } on && /^ +(echo|for|ln|mv|clear_|rm|rmdir|if ours|gsettings|code=0; change|mkdir|cp|keep|change|done_=|return|cat >|light=|piece=|while|old=|! kept)/ && !/^ +(clear_|keep|change)\(\)/ { print NR }' silk/gnome.sh)
[ "$(echo "$steps" | wc -l)" -ge 16 ] && [ "$(for n in $steps; do sed -n "${n}p" silk/gnome.sh; done | grep -c '^ *gsettings set ')" = 1 ] || { echo '  WRONG: the steps are not found'; faults=$((faults + 1)); }
for step in $steps; do for turn in 1 2 3; do
    awk -v n="$step" -v t="$turn" 'NR == n { print "echo >>/tmp/turns; [ $(wc -l </tmp/turns) != " t " ] || exit 9" } { print }' silk/gnome.sh >cut/gnome.sh
    mine
    : >/tmp/turns; code=0; (cd cut && sh gnome.sh >/dev/null 2>&1) || code=$?
    if [ $code = 0 ]; then (cd cut && sh gnome.sh --remove >/dev/null 2>&1) || code=$?; fi
    if [ "$(wc -l </tmp/turns)" -ge "$turn" ]; then killed=$((killed + 1)); elif [ "$turn" = 1 ]; then echo "  WRONG: line $step is never reached"; faults=$((faults + 1)); fi
    if [ $code != 0 ]; then
        [ $((turn % 2)) = 1 ] || (cd silk && sh gnome.sh >/dev/null)
        (cd silk && sh gnome.sh --remove >/dev/null)
    fi
    [ "$(state) $(left)" = "$before 0" ] || { echo "  WRONG: killed at line $step, turn $turn: $(state) $(left)"; faults=$((faults + 1)); }
done; done
echo "  $(echo "$steps" | wc -l) lines, killed $killed times"

echo 'GNOME that does not answer, at each question and each order'
mkdir -p fake; cat >fake/gsettings <<'F'
#!/bin/sh
n=$(($(cat /tmp/asked) + 1)); echo $n >/tmp/asked
[ $n != "$FAILS" ] || exit 1
exec /usr/bin/gsettings "$@"
F
chmod +x fake/gsettings; silent=0
for first in none lumen; do for what in '' --remove; do for turn in 1 2 3 4 5 6 7 8 9 10 11 12 13; do
    mine; [ $first = none ] || (cd lumen && sh gnome.sh >/dev/null)
    [ -z "$what" ] || (cd silk && sh gnome.sh >/dev/null)
    echo 0 >/tmp/asked; code=0; (cd silk && FAILS=$turn PATH=$HOME/fake:$PATH sh gnome.sh $what >/dev/null 2>&1) || code=$?
    [ "$(cat /tmp/asked)" -lt $turn ] || silent=$((silent + 1))
    if [ $code = 0 ]; then      # it asked again, and then all is done
        case $what$(key picture-uri)$(key picture-uri-dark) in *silk*silk*) ;; *) [ "$what $(state)" = "--remove $before" ] ;; esac || { echo "  WRONG: $first, '$what', question $turn: it says that all is well, and has $(state)"; faults=$((faults + 1)); }
    fi
    [ $((turn % 2)) = 1 ] || (cd lumen && sh gnome.sh >/dev/null)
    (cd lumen && sh gnome.sh --remove >/dev/null)
    [ "$(state) $(left)" = "$before 0" ] || { echo "  WRONG: $first, '$what', question $turn: $(state) $(left)"; faults=$((faults + 1)); }
done; done; done
same 'it was silent often enough' "$([ $silent -ge 36 ] && echo yes || echo "$silent times")" yes

echo 'What it refuses'
wrong() { said=$(cd cut && sh gnome.sh 2>&1) && code=0 || code=$?; same "$1" "$code $(echo "$said" | grep -c 'Unpack the whole archive again') $(state) $(left)" "1 1 $before 0"; rm -r cut; cp -r silk cut; }
rm -r cut; cp -r silk cut
rm cut/silk-dark.jpg; wrong 'a picture that is missing'
: >cut/silk-dark.jpg; wrong 'an empty picture'
truncate -s -20000 cut/silk-light.jpg; wrong 'half a picture'
cp cut/silk-dark.jpg cut/silk-light.jpg; wrong 'the dark picture twice'
rm cut/pictures.sha256; wrong 'no list'
sed -i 2d cut/pictures.sha256; wrong 'half a list'
sed -i '2{p;s/dark/more/}' cut/pictures.sha256; wrong 'a longer list'
printf abc >>cut/pictures.sha256; wrong 'a list with half a line more'
rm cut/silk-dark.jpg; same 'Use.sh says it as well' "$(sh cut/Use.sh 2>&1 </dev/null | grep -c 'silk-dark.jpg is not there, or not whole. Unpack the whole archive again') $(state) $(left)" "1 $before 0"
for file in Use.sh Remove.sh; do for part in none empty half; do rm -rf /home/person/alone; mkdir alone; cp silk/$file alone
    case $part in empty) : >alone/gnome.sh ;; half) head -c 4000 silk/gnome.sh >alone/gnome.sh ;; esac; same "$file with an installer that is $part" "$(sh alone/$file 2>&1 </dev/null || echo "ended with $?") $(state) $(left)" "Unpack the whole archive first, and run this in the folder it makes.
ended with 1 $before 0"; done; done
rm -r cut; cp -r silk cut

echo 'Files of somebody else'
there=/home/person/.local/share/backgrounds/impossible-wallpapers lists=/home/person/.local/share/gnome-background-properties
for say in mine ''; do for case in 'before none' 'before.new none' 'before.new silk'; do      # also an empty one, and one that comes when a design is there already
    file=${case% *} first=${case#* }
    [ "$first" = none ] || (cd silk && sh gnome.sh >/dev/null)
    mkdir -p $there; printf %s "$say" >"$there/$file"; was=$(state)
    said=$(cd lumen && sh gnome.sh 2>&1) && code=0 || code=$?
    same "a file $file of somebody else, '$say', after $first" "$code $(echo "$said" | grep -c 'not from here') $(state)" "1 1 $was"
    (cd lumen && sh gnome.sh --remove >/dev/null)
    same 'and stays on the way back' "$([ -f "$there/$file" ] && cat "$there/$file") $(state) $(left)" "$say $before 1"
    rm -f /home/person/.local/share/backgrounds/impossible-wallpapers/before /home/person/.local/share/backgrounds/impossible-wallpapers/before.new
done; done
mkdir -p $there $lists
for file in silk-light.jpg silk-light.jpg.new holiday-deadbeef-light.jpg light.jpg; do echo mine >"$there/$file"; done
for file in impossible-wallpapers-silk.xml impossible-wallpapers-silk.xml.new; do echo mine >"$lists/$file"; done
(cd silk && sh gnome.sh >/dev/null)
echo mine >"$(find $there -mindepth 1 -type d)/holiday.jpg"      # also in the folder that we made
(cd silk && sh gnome.sh >/dev/null); (cd lumen && sh gnome.sh >/dev/null && sh gnome.sh --remove >/dev/null)
same 'theirs outlive three runs and the way back' "$(find $there $lists -type f -exec cat {} + | sort | uniq -c | tr -s ' ') $(left) $(state)" " 7 mine 7 $before"
rm -r /home/person/.local/share/backgrounds/impossible-wallpapers /home/person/.local/share/gnome-background-properties
mkdir -p $lists
mkdir -p $there; echo mine >$there/holiday.jpg; echo mine >.local/share/gnome-background-properties/other.xml
(cd silk && sh gnome.sh >/dev/null); (cd lumen && sh gnome.sh >/dev/null && sh gnome.sh --remove >/dev/null)
same 'others outlive two designs and --remove' "$(cat $there/holiday.jpg .local/share/gnome-background-properties/other.xml | tr '\n' ' ')$(left) $(state)" "mine mine 2 $before"
mine; (cd silk && sh gnome.sh >/dev/null); gsettings set org.gnome.desktop.background picture-uri "'file://$there/holiday.jpg'"; (cd silk && sh gnome.sh --remove >/dev/null)
same 'a picture of the person in our folder stays the background' "$(key picture-uri) $(key picture-uri-dark)" "'file://$there/holiday.jpg' 'file://$d'"; mine
rm $there/holiday.jpg .local/share/gnome-background-properties/other.xml

echo 'A full disk'
export XDG_DATA_HOME=/full/data; tried=0
for first in none silk; do for room in 0 1 600 1200 1900 2600 3300; do
    mine; rm -rf /full/*
    [ $first = none ] || (cd silk && sh gnome.sh >/dev/null)
    was=$(state) free=$(df -k --output=avail /full | tail -1)
    [ "$free" -le $room ] || head -c $(((free - room) * 1024)) /dev/zero >/full/other
    said=$(cd lumen && sh gnome.sh 2>&1) && code=0 || code=$?
    if [ $code != 0 ]; then
        tried=$((tried + 1))
        [ "$(state) $(echo "$said" | grep -c 'Make room on the disk')" = "$was 1" ] || { echo "  WRONG: $first, $room KB: $said $(state)"; faults=$((faults + 1)); }
        [ $first = none ] || (cd silk && sha256sum --quiet -c pictures.sha256 && cmp silk-light.jpg /full/data/backgrounds/impossible-wallpapers/silk-*/light.jpg && cmp silk-dark.jpg /full/data/backgrounds/impossible-wallpapers/silk-*/dark.jpg) || { echo "  WRONG: silk is not whole"; faults=$((faults + 1)); }
        [ $((tried % 2)) = 1 ] || { rm -rf /full/other; (cd lumen && sh gnome.sh >/dev/null) || { echo "  WRONG: $first, $room KB, again"; faults=$((faults + 1)); }; }
    fi
    (cd lumen && sh gnome.sh --remove >/dev/null)
    [ "$(state) $(find /full/data ! -type d 2>/dev/null | wc -l)" = "$before 0" ] || { echo "  WRONG: $first, $room KB, back: $(state)"; faults=$((faults + 1)); }
done; done
same 'it was full often enough' "$([ $tried -ge 8 ] && echo yes || echo "$tried times")" yes
unset XDG_DATA_HOME

echo 'A full disk for the settings'
mine; before=$(state)
(cd silk && sh gnome.sh >/dev/null); was=$(state)
fill() { head -c 9000000 /dev/zero >/settings/other 2>/dev/null || truncate -s -20480 /settings/other; }      # a little room, and not enough
for what in '' --remove; do
    fill; said=$(cd lumen && sh gnome.sh $what 2>&1) && code=0 || code=$?
    same "lumen $what is not said to be done, and the pictures of silk stay" "$code $(echo "$said" | grep -c 'Make room on the disk') $(state) $(cd silk && cmp silk-light.jpg "$there"/silk-*/light.jpg && cmp silk-dark.jpg "$there"/silk-*/dark.jpg && echo whole) $(find /settings -name 'user.*' | wc -l)" "1 1 $was whole 0"
    rm /settings/other
done
(cd lumen && sh gnome.sh --remove >/dev/null); same 'and with room all goes back' "$(state) $(left)" "$before 0"
cat >fake/gsettings <<'F'
#!/bin/sh
[ "$1" = set ] || exec /usr/bin/gsettings "$@"
n=$(($(cat /tmp/asked) + 1)); echo $n >/tmp/asked
[ ! -f /settings/user ] || sleep 4 </settings/user >/dev/null 2>&1 &      # another program still reads the file of now, so its room is not free
[ $n != "$FAILS" ] || head -c 9000000 /dev/zero >/settings/other 2>/dev/null
exec /usr/bin/gsettings "$@"
F
full=0
for first in none silk fresh; do for what in '' --remove; do for turn in 1 2 3; do      # it fills right before the write number <turn>
    case $first$what in none--remove | fresh--remove) continue ;; esac
    mine; [ $first != silk ] || (cd silk && sh gnome.sh >/dev/null)
    [ $first != fresh ] || { rm /settings/user; pkill -f dconf-service; sleep 1; }      # an account in which nobody has changed a setting yet. The service remembers them, so it starts again
    was=$(state); echo 0 >/tmp/asked
    said=$(cd lumen && FAILS=$turn PATH=$HOME/fake:$PATH sh gnome.sh $what 2>&1) && code=0 || code=$?
    whole=whole; [ $first != silk ] || { cmp silk/silk-light.jpg "$there"/silk-*/light.jpg && cmp silk/silk-dark.jpg "$there"/silk-*/dark.jpg; } || whole=broken
    rm -f /settings/other
    if [ "$first$what$turn" = silk3 ]; then      # the way to fill the screen is the same for two designs, so there is no third write
        same 'silk to lumen is two writes' "$code $(cat /tmp/asked)" '0 2'
    elif [ $code = 0 ]; then      # room became free again in that moment: then all of it is done
        case $what$(key picture-uri)$(key picture-uri-dark)$(key picture-options) in *lumen*lumen*zoom*) ;; *) [ "$what $(state)" = "--remove $before" ] ;; esac || { echo "  WRONG: full before write $turn, $first, lumen $what: it says that all is well, and has $(state)"; faults=$((faults + 1)); }
    else full=$((full + 1)); same "full before write $turn, $first, lumen $what: both backgrounds are as they were" "$code $(echo "$said" | grep -c 'Make room on the disk') $(state) $whole" "1 1 $was whole"; fi
    (cd lumen && sh gnome.sh --remove >/dev/null); [ $first = fresh ] || was=$before
    [ "$(state) $(left)" = "$was 0" ] || { echo "  WRONG: and not back: $(state) $(left)"; faults=$((faults + 1)); }
done; done; done
same 'it was full often enough' "$([ $full -ge 5 ] && echo yes || echo "$full times")" yes
echo "$faults faults"; [ "$faults" = 0 ]
