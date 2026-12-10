<p align="center">
  <img src="docs/icon.png" width="128" alt="Pishi icon">
</p>

<h1 align="center">Pishi</h1>

<p align="center"><b>A white (or black) cat that lives on your Linux desktop.</b></p>

<p align="center">
  <a href="https://github.com/alireza-khb/pishi/releases/latest"><img src="https://img.shields.io/github/v/release/alireza-khb/pishi?label=download&color=c8834f" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/platform-Linux-informational?logo=linux&logoColor=white" alt="Linux">
  <img src="https://img.shields.io/badge/python-3.8%2B-blue?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Qt-PyQt5%20%7C%20PySide6-41cd52?logo=qt&logoColor=white" alt="Qt">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license"></a>
</p>

<p align="center">
  <img src="docs/preview.gif" alt="Pishi walking, sitting and napping on the desktop">
</p>

<p align="center">
  <a href="https://github.com/alireza-khb/pishi/releases/latest"><b>⬇ Download the latest release</b></a>
</p>

## Contents

- [About](#about)
- [Requirements](#requirements)
- [Install](#install)
- [Using Pishi](#using-pishi)
- [Update](#update)
- [Uninstall](#uninstall)
- [X11 vs Wayland](#x11-vs-wayland)
- [Troubleshooting](#troubleshooting)
- [How it works](#how-it-works)
- [License](#license)

## About

Pishi sits wherever you put it and, every now and then, plays with a butterfly,
does a big stretch, or curls up for a nap. It floats above your windows.
Click it to change its pose, or drag from it to make it walk (or run) somewhere.
Start it with `--wander` if you'd rather it roamed around and chased your mouse.

**Quick start:** download the `.deb` (Ubuntu, Debian, Mint) or `.rpm` (Fedora, openSUSE) from the
[latest release](https://github.com/alireza-khb/pishi/releases/latest) and double-click it.
Other distros: see [Install](#install).

## Requirements

* Linux with an X11 session, or Wayland with XWayland (see [X11 vs Wayland](#x11-vs-wayland))
* Python 3.8 or newer (already on almost every distro)
* Qt for Python: PyQt5, PySide6 or PySide2 (the .deb and .rpm packages install it for you)

## Install

### Easiest: install the package

Download the file for your distro from the [latest release](https://github.com/alireza-khb/pishi/releases/latest),
then double-click it to open it in your software center and click **Install**.
It installs Qt for Python automatically and puts **Pishi** in your app menu.

| Distro | File | Or from a terminal |
|---|---|---|
| Ubuntu, Debian, Mint, Pop!_OS, Zorin | `pishi_<version>_all.deb` | `sudo apt install ./pishi_*_all.deb` |
| Fedora | `pishi-<version>-1.noarch.rpm` | `sudo dnf install ./pishi-*.noarch.rpm` |
| openSUSE | `pishi-<version>-1.noarch.rpm` | `sudo zypper install ./pishi-*.noarch.rpm` |

Then open **Pishi** from your app menu, or run `pishi` in a terminal
(`pishi --help` lists the options).

To start it when you log in, copy its launcher to your autostart folder:

```sh
mkdir -p ~/.config/autostart && cp /usr/share/applications/pishi.desktop ~/.config/autostart/
```

To remove it: `sudo apt remove pishi` (Debian/Ubuntu), `sudo dnf remove pishi` (Fedora),
or `sudo zypper remove pishi` (openSUSE).

### Any distro: the zip

Use this on Arch and other distros, or if you'd rather not use sudo.

**1. Install Qt for Python.** Pick the line for your distro:

| Distro | Command |
|---|---|
| Ubuntu, Debian, Mint, Pop!_OS | `sudo apt install python3-pyqt5` |
| Fedora | `sudo dnf install python3-qt5` |
| Arch, Manjaro, EndeavourOS | `sudo pacman -S python-pyqt5` |
| openSUSE | `sudo zypper install python3-qt5` |

Or with pip, on any distro: `pip install --user PySide6`. If PySide6 then says the
"xcb" plugin can't load, install the missing library:
`sudo apt install libxcb-cursor0` (Debian/Ubuntu), `sudo dnf install xcb-util-cursor` (Fedora),
`sudo pacman -S xcb-util-cursor` (Arch).

**2. Download and install Pishi:**

```sh
wget https://github.com/alireza-khb/pishi/releases/latest/download/pishi.zip
unzip pishi.zip
cd pishi
./install.sh              # adds Pishi to your app menu
./install.sh --autostart  # same, and starts Pishi when you log in
```

This installs for your user only (no sudo): the app goes to `~/.local/share/pishi`,
the icon into your icon theme, and a launcher into your app menu.
To remove it, run `./uninstall.sh` from the same folder.

Just want to try it without installing? Run `python3 pishi.py` in the unzipped folder.

## Using Pishi

* **Click the cat** to change its pose: standing, then sitting, playing with a butterfly,
  stretching, sleeping, and back to sitting. It holds the pose you chose for a while
  before going back to its own business.
* **Drag from the cat**: press on it, drag the pointer somewhere and let go. The cat gets up
  and walks to that spot. For long drags (about 500 pixels or more) it runs, then slows
  to a walk for the last few steps.
* **Right-click the cat** to make it play, stretch or nap, change its size, make it white or black, add another cat, or send this cat away
  (sending the last cat away quits Pishi).
* **Tray menu** (right-click the tray icon): *Walk around on its own*, *Play with a butterfly*,
  *Stretch*, *Take a nap*, *Size*, *Cat colour* (white or black), *Add a white cat*, *Add a black cat*,
  *Send the white/black cat away* and *Quit*.
* Pishi remembers your cats: next time it starts with the same colours, number of cats and size.
* Everywhere outside the cat, clicks go to your windows as usual.

### Options

```
--size N          size multiplier, e.g. 0.7 or 1.5 (default: last size picked in the menu, else 1)
--speed N         walking pace multiplier, e.g. 0.7 slower or 1.5 faster (default 1)
--coat black      start with a black cat (default: the cats you had last time)
--coat both       one white and one black cat
--cats N          more cats (they take turns being white and black)
--style pixel     use the built-in pixel-art cat instead of the cat/ frames
--color ginger|grey|black|cream   coat colour for the pixel cat
--no-run          always walk, even for long drags
--wander          let it walk around and chase the mouse on its own
--no-chase        with --wander: don't chase the mouse pointer
--primary-only    stay on the primary monitor (by default it uses all monitors)
--click-through   let clicks pass through the cat (turns off click and drag)
```

Example: `python3 pishi.py --coat both --size 1.3`

From a terminal, pass options to `pishi` (package) or `python3 pishi.py` (zip).
To use them from the app menu, copy the launcher to `~/.local/share/applications/pishi.desktop`
(if it isn't there already) and add them to its `Exec=` line, for example `Exec=pishi --size 1.3`.

### Stop it

* Right-click the tray icon and pick **Quit**, or
* press **Ctrl+C** in the terminal you started it from, or
* run `pkill -f pishi.py`.

## Update

* **Package:** download the new `.deb` or `.rpm` and install it the same way. It replaces the old version.
* **Zip:** download the new `pishi.zip`, unzip it and run `./install.sh` again.
  (If you had the older version called Scamper, `install.sh` removes it for you.)

## Uninstall

* **Package:** `sudo apt remove pishi` (Debian/Ubuntu), `sudo dnf remove pishi` (Fedora),
  or `sudo zypper remove pishi` (openSUSE). Also delete `~/.config/autostart/pishi.desktop`
  if you added it.
* **Zip:** run `./uninstall.sh` from the unzipped folder. It stops the cat and deletes
  everything `install.sh` added (the app, its icon, the menu entry and the autostart entry).

## X11 vs Wayland

**X11** (Xfce, MATE, Cinnamon, i3, KDE or GNOME in an "X11"/"Xorg" session): everything works.
You don't need a compositor; the window is cut to the cat's shape.

**Wayland** (default on recent GNOME and KDE): Wayland doesn't let apps place their own
windows or keep them on top, so Pishi starts itself through XWayland automatically.

* **GNOME on Wayland:** the cat runs, but it only sees the mouse pointer while the pointer
  is over another XWayland window, so mouse chasing is patchy. GNOME also has no tray by
  default: quit with `pkill -f pishi.py`, or install the "AppIndicator" GNOME extension.
* **KDE Plasma on Wayland:** works well.
* **Sway, Hyprland and other wlroots desktops:** if the window gets tiled, add a rule to
  float it, for example in Sway: `for_window [title="Pishi"] floating enable, sticky enable`.
* If XWayland is missing, install `xwayland` (`xorg-xwayland` on Arch).

For the best experience, pick an "X11"/"Xorg" session from your login screen's gear menu.

## Troubleshooting

* **Nothing shows up:** run `pishi` (package) or `python3 ~/.local/share/pishi/pishi.py` (zip) in a terminal and read the
  error. "Could not load the Qt platform plugin xcb" means a missing library, see step 1.
* **Clicking the cat does nothing:** make sure you didn't start it with `--click-through`.
* **No icon in the menu right after installing:** log out and back in, or restart your panel.
* **Thin dark edge around the cat:** happens only on X11 with no compositor. Run a compositor
  such as `picom` for smooth edges.
* **Cat is hidden behind fullscreen apps:** expected; fullscreen video and games cover everything.

## How it works

Each cat is a small frameless Qt window (always on top, no taskbar entry) shaped to the
current frame. A 30 fps timer moves the window and plays the animations. The frames live in
`cat/` (walk ×20, run ×17, sit, stretch, play and sleep ×30 each, plus `config.json` with
their frame rate and stride). Frames face right and are mirrored for walking left.
Without `cat/`, or with `--style pixel`, you get a small built-in pixel-art cat
(<img src="docs/pixel-cat.png" height="20" alt="pixel cat">).

To use your own cat, replace the PNGs in `cat/` (same names, same canvas size per set,
cat facing right).

## Project layout

```
pishi.py          the app (single file)
cat/              animation frames and config.json
icons/            app icon as PNGs in hicolor sizes (16 to 512 px)
pishi.desktop     app-menu launcher template
install.sh        per-user installer (--autostart optional)
uninstall.sh      removes everything install.sh added
docs/             images used in this README
packaging/        build-packages.sh: builds the .deb, .rpm and zip into dist/
.github/          workflow that builds the packages and attaches them to each release
```

## License

[MIT](LICENSE)
