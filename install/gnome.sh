#!/bin/sh
# Both pictures of one design as the background of GNOME, which changes them with its style. For this account only.
#
#     sh gnome.sh             use the two pictures beside this file; Settings, Appearance lists the design too
#     sh gnome.sh --remove    the backgrounds from before come back, and nothing of ours stays
#
# Use.sh and Remove.sh do the same for a person who does not type: "Run as a Program" in Files.
#
# When you choose another background yourself, that one stays, also when it is only the one for the dark style. Each run makes a folder of
# its own with a name nobody has, and only what it put there is ever taken away. "before" holds the settings from before and the names of
# those folders. It is written first and goes last, so a run that breaks off, or a full disk, is put right by the next one. It is a link
# that leads nowhere, because a link is there with all it says, or not at all: read it with "readlink before".
# GNOME keeps each of the three settings by itself. So the room for the whole way back is taken first, whether GNOME has written a setting
# yet or not: when the disk is full on the way, it is given back, and the settings from before are written there. It is four times what GNOME
# has now and some more, because the room of an older file is only free when the last program has let go of it.
set -eu
main() {
    data=${XDG_DATA_HOME:-$HOME/.local/share}
    folder=$data/backgrounds/impossible-wallpapers
    lists=$data/gnome-background-properties
    before=$folder/before
    keys='picture-options picture-uri-dark picture-uri'
    store=${XDG_CONFIG_HOME:-$HOME/.config}/dconf/user
    spare=$store.impossible-wallpapers
    here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
    first='# Impossible Wallpapers: what was here before, and which folders are ours'

    fail() { echo "gnome.sh: $*" >&2; exit 1; }
    # GNOME says that all is well also when the disk is full and nothing was kept, so it is asked what it has now.
    get() { gsettings get org.gnome.desktop.background "$1"; }
    has() { [ "$(get "$1")" = "$2" ]; }
    undo() {      # what we wrote goes back, and what the person chose in this moment stays
        how=$1; shift; rm -f "$spare"
        for key in "$@"; do
            at=$(get "$key") || at=
            [ -n "$at" ] && [ "$at" != "$("$how" "$key")" ] || gsettings set org.gnome.desktop.background "$key" "$(now "$key")" || true
        done
    }
    # Each setting is read once before it is written, and that answer decides all. Between the two is the time that GNOME needs to start its
    # program: it has no way to write only when a value is still the same.
    # When the person chose in the meantime, that stays: on the way back the rest goes on, and else nothing is changed (2).
    change() {      # <what says the new value of a key> <the keys in order>: all of them, or none
        mkdir -p "${store%/*}"
        if ! { { [ ! -f "$store" ] || cat "$store" "$store" "$store" "$store"; } && head -c 65536 /dev/urandom; } >"$spare"; then rm -f "$spare"; return 1; fi
        done_=
        for key in $2; do
            to=$("$1" "$key") old_=$(now "$key")
            # shellcheck disable=SC2086
            at=$(get "$key") && [ -n "$at" ] || { undo "$1" $done_; return 1; }
            [ "$at" != "$to" ] || continue
            if [ "$at" != "$old_" ]; then
                [ "$1" = new ] || continue
                # shellcheck disable=SC2086
                undo "$1" $done_; return 2
            fi
            gsettings set org.gnome.desktop.background "$key" "$to" || true
            is=$(get "$key") || is=
            # shellcheck disable=SC2086
            case $is in
                "$to") done_="$key $done_" ;;
                '' | "$at") undo "$1" $key $done_; return 1 ;;
                *) [ "$1" = back ] || { undo "$1" $done_; return 2; } ;;
            esac
        done
        rm -f "$spare"
    }
    lost='GNOME did not keep the change. Make room on the disk, then run this again, or run Remove.sh.'
    kept() { [ -L "$1" ] && [ "$(readlink "$1" | head -n 1)" = "$first" ]; }     # a record of this script
    was() { ! kept "$before" || readlink "$before" | sed -n "s|^$1 ||p"; }
    now() { case $1 in picture-options) echo "$options" ;; picture-uri-dark) echo "$uri_dark" ;; *) echo "$uri" ;; esac; }
    record() {      # the settings from before, and these folders
        echo "$first"
        for key in $keys; do
            if ours "$key"; then value=$(was "$key"); else value=$(now "$key"); fi
            [ -n "$value" ] || return 1
            echo "$key $value"
        done
        for one in "$@"; do echo "piece $one"; done
    }
    keep() {      # never one that is not whole
        text=$(record "$@") || return 1
        ln -s "$text" "$before.new" || return 1
        mv "$before.new" "$before"
    }
    # is this setting still what we made it? The way to fill the screen belongs to the light picture.
    ours() {
        if [ "$1" = picture-options ]; then [ "$options" = "'zoom'" ] && ours picture-uri; return; fi
        at=$(now "$1")
        for one in $(was piece); do case $at in "'file://$folder/$one/light.jpg'" | "'file://$folder/$one/dark.jpg'") return 0 ;; esac; done
        return 1
    }
    back() { was "$1"; }
    clear_() {
        for one in "$@"; do
            rm -f "$lists/impossible-wallpapers-$one.xml" "$folder/$one/light.jpg" "$folder/$one/dark.jpg"
            rmdir "$folder/$one" 2>/dev/null || true      # a file of somebody else keeps it
        done
    }

    # Read once and whole: without all three nothing is changed, because nothing could be brought back.
    uri_dark=$(gsettings get org.gnome.desktop.background picture-uri-dark 2>/dev/null) && [ -n "$uri_dark" ] || fail 'this GNOME has no background for the dark style. Use a newer one: this is tried on GNOME 46 and newer.'
    uri=$(gsettings get org.gnome.desktop.background picture-uri) && options=$(gsettings get org.gnome.desktop.background picture-options) && [ -n "$uri" ] && [ -n "$options" ] || fail 'GNOME does not say which background is there now, so nothing was changed. Run this again.'
    case $folder in *[!A-Za-z0-9/._-]*) fail "the path $folder has a character that a list of GNOME cannot hold as it is." ;; esac

    rm -f "$spare"      # of a run that was killed
    if [ "${1:-}" = --remove ]; then
        ! kept "$before.new" || rm "$before.new"
        said='Nothing of Impossible Wallpapers is here.'
        if kept "$before"; then
            mine=
            for key in $keys; do ! ours "$key" || mine="$mine $key"; done
            change back "$mine" || fail "$lost"      # the light picture last: it says whose the way to fill the screen is
            # shellcheck disable=SC2046
            clear_ $(was piece)
            rm "$before"
            said='Impossible Wallpapers is gone from here.'
            # What was there before is told by its name, so it is only there when its file still is.
            for key in picture-uri picture-uri-dark; do
                at=$(gsettings get org.gnome.desktop.background "$key" | sed -n "s|^'file://\(/[^%]*\)'$|\1|p")
                [ -z "$at" ] || [ -f "$at" ] || said="$said The background from before was $at, and that file is gone. Choose another one in Settings, Appearance."
            done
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
    [ -n "$design" ] && [ "$(grep -c '' "$here/pictures.sha256")" = 2 ] && [ "$(sed -n '2s/^[0-9a-f]\{64\}  //p' "$here/pictures.sha256")" = "$design-dark.jpg" ] || fail "the list pictures.sha256 is not whole. $again"
    (cd "$here" && sha256sum -c pictures.sha256 >/dev/null 2>&1) || fail "$design-light.jpg or $design-dark.jpg is not there, or not whole. $again"
    title=$(echo "$design" | awk '{ gsub("-", " "); print toupper(substr($0, 1, 1)) substr($0, 2) }')

    for one in "$before" "$before.new"; do
        kept "$one" || { [ ! -e "$one" ] && [ ! -L "$one" ]; } || fail "$one is there already, and not from here. Move it to another place, then run this again."
    done
    ! kept "$before.new" || rm "$before.new"
    room='It could not be written, so your background is as it was. Make room on the disk, then run this again, or run Remove.sh.'
    piece=
    while [ -z "$piece" ] || [ -e "$folder/$piece" ] || [ -e "$lists/impossible-wallpapers-$piece.xml" ]; do piece=$design-$(od -An -N4 -tx4 /dev/urandom | tr -d ' \n'); done
    old=$(was piece)
    mkdir -p "$folder" "$lists" || fail "$room"
    # shellcheck disable=SC2086
    keep $old "$piece" || fail "$room"
    unkeep() {      # without a design from before nothing of ours is here
        # shellcheck disable=SC2086
        if [ -n "$old" ]; then keep $old || true; else rm "$before"; rmdir "$folder" 2>/dev/null || true; fi
    }
    give_up() { clear_ "$piece"; unkeep; fail "$room"; }

    light=$folder/$piece/light.jpg dark=$folder/$piece/dark.jpg
    mkdir "$folder/$piece" || { unkeep; fail "$room"; }      # new, so that nothing in it is of somebody else
    cp "$here/$design-light.jpg" "$light" || give_up
    cp "$here/$design-dark.jpg" "$dark" || give_up
    cat >"$lists/impossible-wallpapers-$piece.xml" <<XML || give_up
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
    new() { case $1 in picture-options) echo "'zoom'" ;; picture-uri-dark) echo "'file://$dark'" ;; *) echo "'file://$light'" ;; esac; }
    code=0; change new 'picture-uri picture-uri-dark picture-options' || code=$?      # all pictures are whole now
    if [ $code != 0 ]; then
        uri=$(get picture-uri) && uri_dark=$(get picture-uri-dark) && [ -n "$uri" ] && [ -n "$uri_dark" ] || fail "$lost"
        case "$uri $uri_dark" in *"/$piece/"*) fail "$lost" ;; esac
        [ $code = 1 ] || room="You chose another background while this was running, so that one stays. Run this again to use $title."
        give_up
    fi
    # shellcheck disable=SC2086
    clear_ $old
    keep "$piece" || true      # the longer one is as right
    echo "$title is your background, light and dark. It follows Settings, Appearance, Style. To go back, run Remove.sh."
}
main "$@"
