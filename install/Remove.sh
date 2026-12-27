#!/bin/sh
# In Files: a right click on this, then "Run as a Program".
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if [ "$(tail -n 1 "$here/gnome.sh" 2>/dev/null)" = 'main "$@"' ]; then sh "$here/gnome.sh" --remove; else echo 'Unpack the whole archive first, and run this in the folder it makes.'; false; fi
went=$?
[ ! -t 0 ] || { printf '\nPress Enter to close this window. '; read -r _; }
exit $went
