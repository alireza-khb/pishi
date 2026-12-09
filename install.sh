#!/bin/sh
# Installs Pishi for the current user (no sudo needed):
#   ~/.local/share/pishi/          the app and its cat frames
#   ~/.local/share/icons/hicolor/  the app icon
#   ~/.local/share/applications/   the app-menu entry
# Add --autostart to also start Pishi when you log in.
set -e
here=$(cd "$(dirname "$0")" && pwd)
data="${XDG_DATA_HOME:-$HOME/.local/share}"
dest="$data/pishi"

if ! python3 -c "import PySide6" 2>/dev/null && ! python3 -c "import PyQt5" 2>/dev/null \
   && ! python3 -c "import PySide2" 2>/dev/null; then
  echo "Note: Qt for Python is not installed yet. See README.md, step 1 (e.g. sudo apt install python3-pyqt5)."
fi

# Pishi used to be called Scamper: remove an old Scamper install if there is one.
if [ -d "$data/scamper" ] || [ -f "$data/applications/scamper.desktop" ]; then
  pkill -f 'python.*scamper\.py' 2>/dev/null || true
  rm -rf "$data/scamper"
  rm -f "$data/applications/scamper.desktop" "$HOME/.config/autostart/scamper.desktop"
  echo "Removed the old Scamper install (Pishi replaces it)."
fi

mkdir -p "$dest" "$data/applications"
cp "$here/pishi.py" "$dest/"
rm -rf "$dest/cat" "$dest/icons"
cp -r "$here/cat" "$here/icons" "$dest/"

# Icon into the user's icon theme, so menus and docks show it.
for dir in "$here"/icons/hicolor/*/apps; do
  size=$(basename "$(dirname "$dir")")
  mkdir -p "$data/icons/hicolor/$size/apps"
  cp "$dir/pishi.png" "$data/icons/hicolor/$size/apps/"
done
gtk-update-icon-cache -q -t "$data/icons/hicolor" 2>/dev/null || true

sed "s|%h|$HOME|" "$here/pishi.desktop" > "$data/applications/pishi.desktop"
update-desktop-database -q "$data/applications" 2>/dev/null || true

if [ "$1" = "--autostart" ]; then
  mkdir -p "$HOME/.config/autostart"
  cp "$data/applications/pishi.desktop" "$HOME/.config/autostart/"
  echo "Pishi will start when you log in."
fi
echo "Installed. Find 'Pishi' in your app menu, or run: python3 $dest/pishi.py"
