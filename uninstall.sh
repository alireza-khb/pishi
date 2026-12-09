#!/bin/sh
# Stops Pishi and removes everything install.sh added.
data="${XDG_DATA_HOME:-$HOME/.local/share}"
pkill -f 'python.*pishi\.py' 2>/dev/null
rm -rf "$data/pishi"
rm -f "$data/applications/pishi.desktop" "$HOME/.config/autostart/pishi.desktop"
rm -f "$data"/icons/hicolor/*/apps/pishi.png "$data/icons/hicolor/scalable/apps/pishi.svg"
gtk-update-icon-cache -q -t "$data/icons/hicolor" 2>/dev/null || true
update-desktop-database -q "$data/applications" 2>/dev/null || true
echo "Pishi removed."
