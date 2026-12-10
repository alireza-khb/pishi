#!/bin/sh
# Builds dist/pishi_<version>_all.deb for Ubuntu (needs dpkg-deb).
# Run from anywhere: ./packaging/build-packages.sh
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
version=$(cat "$root/VERSION")
dist="$root/dist"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$dist"

# Files laid out the way the package installs them.
stage="$work/stage"
mkdir -p "$stage/usr/bin" "$stage/usr/share/pishi" "$stage/usr/share/applications" \
         "$stage/usr/share/doc/pishi"
install -m 755 "$root/pishi.py" "$stage/usr/share/pishi/pishi.py"
cp -r "$root/cat" "$root/icons" "$stage/usr/share/pishi/"
mkdir -p "$stage/usr/share/icons"
cp -r "$root/icons/hicolor" "$stage/usr/share/icons/"
cat > "$stage/usr/bin/pishi" <<'SH'
#!/bin/sh
exec /usr/bin/python3 /usr/share/pishi/pishi.py "$@"
SH
chmod 755 "$stage/usr/bin/pishi"
sed -e 's|^Exec=.*|Exec=pishi|' "$root/pishi.desktop" > "$stage/usr/share/applications/pishi.desktop"
cp "$root/README.md" "$root/CHANGELOG.md" "$stage/usr/share/doc/pishi/"
cp "$root/LICENSE" "$stage/usr/share/doc/pishi/copyright"
find "$stage" -type d -exec chmod 755 {} +
find "$stage" -type f ! -perm -u+x -exec chmod 644 {} +

# .deb (Ubuntu)
command -v dpkg-deb >/dev/null || { echo 'dpkg-deb is needed to build the .deb'; exit 1; }
{
  deb="$work/deb"
  cp -a "$stage" "$deb"
  mkdir -p "$deb/DEBIAN"
  size=$(du -sk "$deb/usr" | cut -f1)
  cat > "$deb/DEBIAN/control" <<CTL
Package: pishi
Version: $version
Section: games
Priority: optional
Architecture: all
Depends: python3, python3-pyqt5
Installed-Size: $size
Maintainer: alireza-khb <alireza-khb@users.noreply.github.com>
Homepage: https://github.com/alireza-khb/pishi
Description: white or black cat that lives on your desktop
 Pishi sits on your Linux desktop, plays with a butterfly, stretches and
 naps. Click it to change its pose, or drag from it to make it walk.
CTL
  cat > "$deb/DEBIAN/prerm" <<'SH'
#!/bin/sh
pkill -f '/usr/share/pishi/pishi\.py' 2>/dev/null || true
exit 0
SH
  chmod 755 "$deb/DEBIAN/prerm"
  dpkg-deb --root-owner-group --build "$deb" "$dist/pishi_${version}_all.deb" >/dev/null
  echo "Built dist/pishi_${version}_all.deb"
}

