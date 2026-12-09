<p align="center">
  <img src="docs/icon.png" width="128" alt="Pishi icon">
</p>

<h1 align="center">Pishi</h1>

<p align="center"><b>A white cat that lives on your Linux desktop.</b></p>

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

**Quick start** (Ubuntu/Debian; other distros in [Install](#install)):

```sh
sudo apt install python3-pyqt5 unzip wget
wget https://github.com/alireza-khb/pishi/releases/latest/download/pishi.zip
unzip pishi.zip && cd pishi && ./install.sh
```

## Requirements

* Linux with an X11 session, or Wayland with XWayland (see [X11 vs Wayland](#x11-vs-wayland))
* Python 3.8 or newer (already on almost every distro)
* Qt for Python: PyQt5, PySide6 or PySide2, whichever you have

## Install

### 1. Install Qt for Python

Pick the line for your distro (system packages, no pip needed):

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

### 2. Download Pishi

Download **pishi.zip** from the [latest release](https://github.com/alireza-khb/pishi/releases/latest)
and unzip it, or from a terminal:

```sh
wget https://github.com/alireza-khb/pishi/releases/latest/download/pishi.zip
unzip pishi.zip
cd pishi
```

Or clone the repository:

```sh
git clone https://github.com/alireza-khb/pishi.git
cd pishi
```

### 3. Install it

```sh
./install.sh              # adds Pishi to your app menu
./install.sh --autostart  # same, and starts Pishi when you log in
```

This installs for your user only (no sudo): the app goes to `~/.local/share/pishi`,
the icon into your icon theme, and a launcher into your app menu.
Then open **Pishi** from the app menu.

Just want to try it without installing? Run `python3 pishi.py` in the unzipped folder.

## Using Pishi

* **Click the cat** to change its pose: standing, then sitting, playing with a butterfly,
  stretching, sleeping, and back to sitting. It holds the pose you chose for a while
  before going back to its own business.
* **Drag from the cat**: press on it, drag the pointer somewhere and let go. The cat gets up
  and walks to that spot. For long drags (about 500 pixels or more) it runs, then slows
  to a walk for the last few steps.
* **Tray menu** (right-click the tray icon): *Walk around on its own*, *Play with a butterfly*,
  *Take a nap* and *Quit*.
* Everywhere outside the cat, clicks go to your windows as usual.

### Options

```
--size N          size multiplier, e.g. 0.7 or 1.5 (default 1; try 1.5 on 4K)
--speed N         walking pace multiplier, e.g. 0.7 slower or 1.5 faster (default 1)
--cats N          more cats
--style pixel     use the built-in pixel-art cat instead of the cat/ frames
--color ginger|grey|black|cream   coat colour for the pixel cat
--no-run          always walk, even for long drags
--wander          let it walk around and chase the mouse on its own
--no-chase        with --wander: don't chase the mouse pointer
--primary-only    stay on the primary monitor (by default it uses all monitors)
--click-through   let clicks pass through the cat (turns off click and drag)
```

Example: `python3 pishi.py --cats 2 --size 1.3`

To use options from the app menu, edit the `Exec=` line in
`~/.local/share/applications/pishi.desktop` (and `~/.config/autostart/pishi.desktop`
if you use autostart), for example
`Exec=python3 /home/you/.local/share/pishi/pishi.py --size 1.3`.

### Stop it

* Right-click the tray icon and pick **Quit**, or
* press **Ctrl+C** in the terminal you started it from, or
* run `pkill -f pishi.py`.

## Update

Download the new release, unzip it, and run `./install.sh` again. It replaces the old files.
(If you had the older version called Scamper, `install.sh` removes it for you.)

## Uninstall

From the unzipped folder:

```sh
./uninstall.sh
```

It stops the cat and deletes everything `install.sh` added
(the app, its icon, the menu entry and the autostart entry).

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

* **Nothing shows up:** run `python3 ~/.local/share/pishi/pishi.py` in a terminal and read the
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
```

## License

[MIT](LICENSE)
