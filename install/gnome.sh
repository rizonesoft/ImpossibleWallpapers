#!/bin/sh
# Both pictures of one design as the background of GNOME, which changes them with its style. For this account only.
#
#     sh gnome.sh             use the two pictures beside this file; Settings, Appearance lists the design too
#     sh gnome.sh --remove    the backgrounds from before come back, and nothing of ours stays
#
# When you choose another background yourself, that one stays, also when it is only the one for the dark style. The file "before" holds
# the settings from before and the name of each file that is ours. It is written first and goes last, so a run that breaks off, or a full
# disk, is put right by the next one.
set -eu
main() {
    data=${XDG_DATA_HOME:-$HOME/.local/share}
    folder=$data/backgrounds/impossible-wallpapers
    lists=$data/gnome-background-properties
    before=$folder/before
    keys='picture-options picture-uri-dark picture-uri'
    here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)

    fail() { echo "gnome.sh: $*" >&2; exit 1; }
    get() { gsettings get org.gnome.desktop.background "$1"; }
    set_() { gsettings set org.gnome.desktop.background "$1" "$2"; }
    first='# Impossible Wallpapers: what was here before, and which files are ours'
    kept() { [ -f "$1" ] && { [ ! -s "$1" ] || [ "$(head -n 1 "$1")" = "$first" ]; }; }     # a file of this script, or an empty one
    # is this setting still what we made it? The way to fill the screen belongs to the light picture.
    ours() {
        case $1 in
            picture-options) [ "$(get picture-options)" = "'zoom'" ] && ours picture-uri ;;
            *) at=$(get "$1"); at=${at#"'file://"}; mine "${at%"'"}" ;;
        esac
    }
    was() { ! kept "$before" || sed -n "s|^$1 ||p" "$before"; }
    mine() { was file | grep -qxF -- "$1"; }

    get picture-uri-dark >/dev/null 2>&1 || fail 'this GNOME has no background for the dark style. It has to be GNOME 46 or newer.'
    case $folder in *[!A-Za-z0-9/._-]*) fail "the path $folder has a character that a list of GNOME cannot hold as it is." ;; esac

    if [ "${1:-}" = --remove ]; then
        if ! kept "$before"; then
            ! kept "$before.new" || rm -f "$before.new"
            rmdir "$folder" 2>/dev/null || true      # of a run that broke off before it had changed anything
            echo 'Nothing of Impossible Wallpapers is here.'
            return
        fi
        for key in $keys; do      # the light picture last: it says whose the way to fill the screen is
            if ours "$key"; then
                value=$(was "$key")
                if [ -n "$value" ]; then set_ "$key" "$value"; else gsettings reset org.gnome.desktop.background "$key"; fi
            fi
        done
        was file | while read -r file; do rm -f "$file" "$file.new"; done
        rm -f "$before.new" "$before"
        rmdir "$folder" 2>/dev/null || true      # a file of somebody else keeps it
        echo 'Impossible Wallpapers is gone from here.'
        return
    fi
    [ $# = 0 ] || fail 'it knows --remove and nothing else.'

    # Nothing is changed before the whole archive is found to be there and right.
    again='Unpack the whole archive again, and run this in the folder it makes.'
    [ -f "$here/pictures.sha256" ] || fail "the list pictures.sha256 is not beside this file. $again"
    design=$(sed -n '1s/^[0-9a-f]\{64\}  \([a-z0-9-]*\)-light\.jpg$/\1/p' "$here/pictures.sha256")
    [ -n "$design" ] && [ "$(sed -n '2s/^[0-9a-f]\{64\}  //p' "$here/pictures.sha256")" = "$design-dark.jpg" ] || fail "the list pictures.sha256 is not whole. $again"
    (cd "$here" && sha256sum -c pictures.sha256 >/dev/null 2>&1) || fail "$design-light.jpg or $design-dark.jpg is not there, or not whole. $again"
    title=$(echo "$design" | awk '{ gsub("-", " "); print toupper(substr($0, 1, 1)) substr($0, 2) }')

    other='is there already, and not from here. Move it to another place, then run this again.'
    light=$folder/$design-light.jpg dark=$folder/$design-dark.jpg list=$lists/impossible-wallpapers-$design.xml
    for file in "$light" "$dark" "$list"; do
        mine "$file" || for one in "$file" "$file.new"; do [ ! -e "$one" ] || fail "$one $other"; done
    done
    for one in "$before" "$before.new"; do [ ! -e "$one" ] || kept "$one" || fail "$one $other"; done
    room='It could not be written, so your background is as it was. Make room on the disk, then run this again, or run it with --remove.'
    mkdir -p "$folder" "$lists" || fail "$room"
    {
        echo "$first"
        for key in $keys; do
            if ours "$key"; then value=$(was "$key"); else value=$(get "$key"); fi
            [ -z "$value" ] || echo "$key $value"
        done
        { was file; for file in "$light" "$dark" "$list"; do echo "$file"; done; } | sort -u | sed 's/^/file /'
    } >"$before.new" || fail "$room"
    mv "$before.new" "$before"

    cp "$here/$design-light.jpg" "$light.new" || fail "$room"
    cp "$here/$design-dark.jpg" "$dark.new" || fail "$room"
    cat >"$list.new" <<XML || fail "$room"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">
<wallpapers>
  <wallpaper deleted="false">
    <name>$title</name>
    <filename>$light</filename>
    <filename-dark>$dark</filename-dark>
    <options>zoom</options>
    <shade_type>solid</shade_type>
    <pcolor>#000000</pcolor>
    <scolor>#000000</scolor>
  </wallpaper>
</wallpapers>
XML
    for file in "$light" "$dark" "$list"; do mv "$file.new" "$file"; done      # all are whole now
    set_ picture-uri "'file://$light'"
    set_ picture-uri-dark "'file://$dark'"
    set_ picture-options "'zoom'"
    echo "$title is your background, light and dark. It follows Settings, Appearance, Style. To go back: sh gnome.sh --remove"
}
main "$@"
