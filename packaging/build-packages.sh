#!/bin/sh
# Builds dist/pishi_<version>_all.deb and dist/pishi-<version>-1.noarch.rpm
# (needs dpkg-deb for the .deb and rpmbuild for the .rpm), plus dist/pishi.zip.
# Run from anywhere: ./packaging/build-packages.sh
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
version=$(cat "$root/VERSION")
dist="$root/dist"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$dist"

# Files laid out the way both packages install them.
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

# .deb (Debian, Ubuntu, Mint, Pop!_OS)
if command -v dpkg-deb >/dev/null; then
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
fi

# .rpm (Fedora, openSUSE)
if command -v rpmbuild >/dev/null; then
  rpmtop="$work/rpm"
  mkdir -p "$rpmtop/SPECS"
  cat > "$rpmtop/SPECS/pishi.spec" <<SPEC
Name:           pishi
Version:        $version
Release:        1
Summary:        A white or black cat that lives on your desktop
License:        MIT
URL:            https://github.com/alireza-khb/pishi
BuildArch:      noarch
Requires:       python3
Requires:       python3-qt5

%description
Pishi sits on your Linux desktop, plays with a butterfly, stretches and
naps. Click it to change its pose, or drag from it to make it walk.

%install
mkdir -p %{buildroot}
cp -a $stage/. %{buildroot}/

%preun
pkill -f '/usr/share/pishi/pishi\.py' 2>/dev/null || true

%files
/usr/bin/pishi
/usr/share/pishi
/usr/share/applications/pishi.desktop
/usr/share/icons/hicolor/*/apps/pishi.png
%doc /usr/share/doc/pishi
SPEC
  rpmbuild --quiet --define "_topdir $rpmtop" --define "__brp_mangle_shebangs %{nil}" \
           -bb "$rpmtop/SPECS/pishi.spec"
  cp "$rpmtop"/RPMS/noarch/*.rpm "$dist/"
  echo "Built dist/$(basename "$rpmtop"/RPMS/noarch/*.rpm)"
fi

# .zip (any distro, with install.sh)
( cd "$work" && mkdir zip && cp -r "$root" zip/pishi && rm -rf zip/pishi/.git zip/pishi/dist zip/pishi/docs \
  zip/pishi/.gitignore zip/pishi/packaging zip/pishi/__pycache__ && cd zip && zip -qr "$dist/pishi.zip" pishi )
echo "Built dist/pishi.zip"
