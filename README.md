<p align="center">
  <img src="docs/icon.png" width="128" alt="Pishi icon">
</p>

<h1 align="center">Pishi</h1>

<p align="center"><b>A white (or black) cat that lives on your Ubuntu desktop.</b></p>

<p align="center">
  <a href="https://github.com/alireza-khb/pishi/releases/latest"><img src="https://img.shields.io/github/v/release/alireza-khb/pishi?label=download&color=c8834f" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/platform-Ubuntu-E95420?logo=ubuntu&logoColor=white" alt="Ubuntu">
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
- [Install](#install)
- [Using Pishi](#using-pishi)
- [Update](#update)
- [Uninstall](#uninstall)
- [Wayland](#wayland)
- [Troubleshooting](#troubleshooting)
- [How it works](#how-it-works)
- [License](#license)

## About

Pishi sits wherever you put it and, every now and then, plays with a butterfly,
does a big stretch, or curls up for a nap. It floats above your windows.
Click it to change its pose, or drag from it to make it walk (or run) somewhere.
Right-click it to make it white or black, bigger or smaller, or to add more cats.
Start it with `--wander` if you'd rather it roamed around and chased your mouse.

Pishi is made for **Ubuntu** (22.04 and newer).

## Install

1. Download `pishi_<version>_all.deb` from the
   [latest release](https://github.com/alireza-khb/pishi/releases/latest).
2. Double-click it to open it in App Center and click **Install**, or from a terminal
   in your Downloads folder:

   ```sh
   sudo apt install ./pishi_*_all.deb
   ```

3. Open **Pishi** from your app menu, or run `pishi` in a terminal
   (`pishi --help` lists the options).

The package installs everything Pishi needs (Python and Qt) for you.

To start it when you log in, copy its launcher to your autostart folder:

```sh
mkdir -p ~/.config/autostart && cp /usr/share/applications/pishi.desktop ~/.config/autostart/
```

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

Example: `pishi --coat both --size 1.3`

From a terminal, pass options to `pishi`.
To use them from the app menu, copy the launcher to `~/.local/share/applications/pishi.desktop`
(if it isn't there already) and add them to its `Exec=` line, for example `Exec=pishi --size 1.3`.

### Stop it

* Right-click the tray icon and pick **Quit**, or
* press **Ctrl+C** in the terminal you started it from, or
* run `pkill -f pishi.py`, or
* right-click the last cat and pick **Send Pishi away (quit)**.

## Update

Download the new `.deb` and install it the same way. It replaces the old version.

## Uninstall

```sh
sudo apt remove pishi
```

Also delete `~/.config/autostart/pishi.desktop` if you added it, and `~/.config/pishi`
to forget your saved cats and size.

If you installed an older version with `./install.sh`, run `./uninstall.sh` from that folder.

## Wayland

Ubuntu uses Wayland by default. Wayland doesn't let apps place their own windows or keep
them on top, so Pishi starts itself through XWayland automatically. The cat works, but it
only sees the mouse pointer while the pointer is over another XWayland window, so mouse
chasing with `--wander` is patchy.

Ubuntu shows Pishi's tray icon in the top bar. If you don't see it, right-click the cat
for the same menu.

For the best experience, pick **Ubuntu on Xorg** from the gear menu on the login screen.

## Troubleshooting

* **Nothing shows up:** run `pishi` in a terminal and read the error.
  "Could not load the Qt platform plugin xcb" means a missing library:
  `sudo apt install libxcb-cursor0`.
* **Clicking the cat does nothing:** make sure you didn't start it with `--click-through`.
* **No icon in the menu right after installing:** log out and back in.
* **Cat is hidden behind fullscreen apps:** expected; fullscreen video and games cover everything.

## How it works

Each cat is a small frameless Qt window (always on top, no taskbar entry) shaped to the
current frame. A 30 fps timer moves the window and plays the animations. The frames live in
`cat/` (walk ×20, run ×17, sit, stretch, play and sleep ×30 each, plus `config.json` with
their frame rate and stride). Frames face right and are mirrored for walking left.
Settings (your cats and size) are saved in `~/.config/pishi/settings.json`.
Without `cat/`, or with `--style pixel`, you get a small built-in pixel-art cat
(<img src="docs/pixel-cat.png" height="20" alt="pixel cat">).

To use your own cat, replace the PNGs in `cat/` (same names, same canvas size per set,
cat facing right).

## Project layout

```
pishi.py          the app (single file)
cat/              white cat animation frames and config.json
cat/black/        the same frames as a black cat
tools/            make-black-cat.py: rebuilds cat/black/ from the white frames
icons/            app icon as PNGs in hicolor sizes (16 to 512 px)
pishi.desktop     app-menu launcher template
install.sh        per-user install from a checkout (no sudo); uninstall.sh removes it
docs/             images used in this README
packaging/        build-packages.sh: builds the .deb into dist/
.github/          workflow that builds the .deb and attaches it to each release
```

## License

[MIT](LICENSE)
