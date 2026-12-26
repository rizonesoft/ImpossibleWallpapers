#!/bin/sh
# Both pictures of one design as the background of GNOME, which changes them with its style. For this account only.
#
#     sh gnome.sh             use the two pictures beside this file; Settings, Appearance lists the design too
#     sh gnome.sh --remove    the backgrounds from before come back, and nothing of ours stays
#
# When you choose another background yourself, that one stays, also when it is only the one for the dark style. Each run makes a folder of
# its own with a name nobody has, and only what it put there is ever taken away. "before" holds the settings from before and the names of
# those folders. It is written first and goes last, so a run that breaks off, or a full disk, is put right by the next one. It is a link
# that leads nowhere, because a link is there with all it says, or not at all: read it with "readlink before".
set -eu
main() {
    data=${XDG_DATA_HOME:-$HOME/.local/share}
    folder=$data/backgrounds/impossible-wallpapers
    lists=$data/gnome-background-properties
    before=$folder/before
    keys='picture-options picture-uri-dark picture-uri'
    here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
    first='# Impossible Wallpapers: what was here before, and which folders are ours'

    fail() { echo "gnome.sh: $*" >&2; exit 1; }
    get() { gsettings get org.gnome.desktop.background "$1"; }
    set_() { gsettings set org.gnome.desktop.background "$1" "$2"; }
    kept() { [ -L "$1" ] && [ "$(readlink "$1" | head -n 1)" = "$first" ]; }     # a record of this script
    was() { ! kept "$before" || readlink "$before" | sed -n "s|^$1 ||p"; }
    record() {      # the settings from before, and these folders
        {
            echo "$first"
            for key in $keys; do
                if ours "$key"; then value=$(was "$key"); else value=$(get "$key"); fi
                [ -z "$value" ] || echo "$key $value"
            done
            for one in "$@"; do echo "piece $one"; done
        }
    }
    keep() { ln -s "$1" "$before.new" && mv "$before.new" "$before"; }
    # is this setting still what we made it? The way to fill the screen belongs to the light picture.
    ours() {
        if [ "$1" = picture-options ]; then [ "$(get picture-options)" = "'zoom'" ] && ours picture-uri; return; fi
        at=$(get "$1")
        for one in $(was piece); do case $at in "'file://$folder/$one/light.jpg'" | "'file://$folder/$one/dark.jpg'") return 0 ;; esac; done
        return 1
    }
    clear_() {
        for one in "$@"; do
            rm -f "$lists/impossible-wallpapers-$one.xml" "$folder/$one/light.jpg" "$folder/$one/dark.jpg"
            rmdir "$folder/$one" 2>/dev/null || true      # a file of somebody else keeps it
        done
    }

    get picture-uri-dark >/dev/null 2>&1 || fail 'this GNOME has no background for the dark style. Use a newer one: this is tried on GNOME 46 and newer.'
    case $folder in *[!A-Za-z0-9/._-]*) fail "the path $folder has a character that a list of GNOME cannot hold as it is." ;; esac

    if [ "${1:-}" = --remove ]; then
        ! kept "$before.new" || rm "$before.new"
        said='Nothing of Impossible Wallpapers is here.'
        if kept "$before"; then
            for key in $keys; do      # the light picture last: it says whose the way to fill the screen is
                if ours "$key"; then
                    value=$(was "$key")
                    if [ -n "$value" ]; then set_ "$key" "$value"; else gsettings reset org.gnome.desktop.background "$key"; fi
                fi
            done
            # shellcheck disable=SC2046
            clear_ $(was piece)
            rm "$before"
            said='Impossible Wallpapers is gone from here.'
        fi
        rmdir "$folder" 2>/dev/null || true      # a file of somebody else keeps it
        echo "$said"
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

    for one in "$before" "$before.new"; do
        kept "$one" || { [ ! -e "$one" ] && [ ! -L "$one" ]; } || fail "$one is there already, and not from here. Move it to another place, then run this again."
    done
    ! kept "$before.new" || rm "$before.new"
    room='It could not be written, so your background is as it was. Make room on the disk, then run this again, or run it with --remove.'
    piece=$design-$(od -An -N4 -tx4 /dev/urandom | tr -d ' \n')
    old=$(was piece)
    mkdir -p "$folder" "$lists" || fail "$room"
    # shellcheck disable=SC2086
    keep "$(record $old "$piece")" || fail "$room"

    light=$folder/$piece/light.jpg dark=$folder/$piece/dark.jpg
    mkdir "$folder/$piece" || fail "$room"      # new, so that nothing in it is of somebody else
    cp "$here/$design-light.jpg" "$light" || { clear_ "$piece"; fail "$room"; }
    cp "$here/$design-dark.jpg" "$dark" || { clear_ "$piece"; fail "$room"; }
    cat >"$lists/impossible-wallpapers-$piece.xml" <<XML || { clear_ "$piece"; fail "$room"; }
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
    set_ picture-uri "'file://$light'"      # all are whole now
    set_ picture-uri-dark "'file://$dark'"
    set_ picture-options "'zoom'"
    # shellcheck disable=SC2086
    clear_ $old
    keep "$(record "$piece")" || true      # the longer one is as right
    echo "$title is your background, light and dark. It follows Settings, Appearance, Style. To go back: sh gnome.sh --remove"
}
main "$@"
