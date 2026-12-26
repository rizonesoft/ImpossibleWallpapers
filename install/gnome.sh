#!/bin/sh
# Both pictures of one design as the background of GNOME, which changes them with its style. For this account only.
#
#     sh gnome.sh             use the two pictures beside this file; Settings, Appearance lists the design too
#     sh gnome.sh --remove    the backgrounds from before come back, and nothing of ours stays
#
# When you choose another background yourself, that one stays.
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
    ours() { case $(get picture-uri) in "'file://$folder/"*) return 0 ;; esac; return 1; }

    get picture-uri-dark >/dev/null 2>&1 || fail 'this is not GNOME 42 or newer.'
    case $folder in *[!A-Za-z0-9/._-]*) fail "the path $folder has a character that a list of GNOME cannot hold as it is." ;; esac

    if [ "${1:-}" = --remove ]; then
        [ -d "$folder" ] || { echo 'Nothing of Impossible Wallpapers is here.'; return; }
        if ours; then
            for key in $keys; do      # picture-uri last: until then a run that is killed can be repeated
                value=
                [ ! -f "$before" ] || value=$(sed -n "s/^$key //p" "$before")
                if [ -n "$value" ]; then set_ "$key" "$value"; else gsettings reset org.gnome.desktop.background "$key"; fi
            done
        fi
        rm -f "$lists"/impossible-wallpapers-*.xml
        rm -rf "$folder"
        echo 'Impossible Wallpapers is gone from here.'
        return
    fi
    [ $# = 0 ] || fail 'it knows --remove and nothing else.'

    set -- "$here"/*-light.jpg
    [ $# = 1 ] && [ -f "$1" ] || fail 'beside this file there has to be one picture that ends in -light.jpg. Unpack the whole archive first.'
    design=$(basename "$1" -light.jpg)
    [ -f "$here/$design-dark.jpg" ] || fail "$design-dark.jpg is not beside this file. Unpack the whole archive first."
    case $design in *[!a-z0-9-]*) fail "$design is no name of a design." ;; esac
    title=$(echo "$design" | awk '{ gsub("-", " "); print toupper(substr($0, 1, 1)) substr($0, 2) }')

    mkdir -p "$folder" "$lists"
    if ! ours || [ ! -f "$before" ]; then
        for key in $keys; do echo "$key $(get "$key")"; done >"$before.new"
        mv "$before.new" "$before"
    fi
    for mode in light dark; do
        cp "$here/$design-$mode.jpg" "$folder/.new"
        mv "$folder/.new" "$folder/$design-$mode.jpg"
    done
    cat >"$folder/.new" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">
<wallpapers>
  <wallpaper deleted="false">
    <name>$title</name>
    <filename>$folder/$design-light.jpg</filename>
    <filename-dark>$folder/$design-dark.jpg</filename-dark>
    <options>zoom</options>
    <shade_type>solid</shade_type>
    <pcolor>#000000</pcolor>
    <scolor>#000000</scolor>
  </wallpaper>
</wallpapers>
XML
    mv "$folder/.new" "$lists/impossible-wallpapers-$design.xml"
    set_ picture-uri "'file://$folder/$design-light.jpg'"     # first: from here on --remove knows that it is ours
    set_ picture-uri-dark "'file://$folder/$design-dark.jpg'"
    set_ picture-options "'zoom'"
    echo "$title is your background, light and dark. It follows Settings, Appearance, Style. To go back: sh gnome.sh --remove"
}
main "$@"
