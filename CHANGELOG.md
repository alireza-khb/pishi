# Changelog

## 2.3.0 (2026-12-10)

- *Stretch* in the tray menu.
- *Size* menu (tray and right-click): Bigger, Smaller, or Small / Medium / Large / Extra large; changes the cats right away.
- Right-click a cat: play, stretch or nap, *Make it white* / *Make it black*, add a cat, or send this cat away (the white one too).
- Tray menu: *Cat colour* switches all cats to white or black; *Send the white/black cat away*.
- Ubuntu only: the release has just the .deb (no more .rpm or zip), and the README covers Ubuntu.
- Pishi remembers your cats (colours, how many, and size) in `~/.config/pishi/settings.json` and starts with them next time.

## 2.2.0 (2026-12-09)

- New **black cat**: the same animations, recoloured (amber eyes, red collar, gold bell). Frames in `cat/black/`.
- `--coat black` for a black cat, `--coat both` for one of each; extra `--cats` take turns being white and black.
- Tray menu: *Add a white cat*, *Add a black cat*, *Send a cat away*.
- `tools/make-black-cat.py` rebuilds `cat/black/` from the white frames (needs numpy, scipy, Pillow).

## 2.1.0 (2026-12-09)

- Renamed from Scamper to **Pishi**.
- New app icon (Pishi's own head with collar and bell), shown in the app menu, dock and tray.
- `install.sh` installs the icon into your icon theme and removes an old Scamper install.
- `uninstall.sh` also removes the icon.
- New .deb (Debian, Ubuntu, Mint) and .rpm (Fedora, openSUSE) packages: double-click to install, Qt comes along automatically.

## 2.0.0 (2026-11-27)

- New cat built from hand-picked animation GIFs, one consistent look and size.
- Walk (20 frames), run (17 frames), sit, stretch, play with a butterfly, sleep.
- Every clip plays at its recorded speed (10 fps); walk and run are paced by stride, so paws don't slide.
- Stays in place with idle gestures (sit, play, stretch, nap); `--wander` to roam.
- Click: sit, play, stretch, sleep, sit. Drag: short drags walk, long drags run then slow to a walk; `--no-run` to always walk.
- Works across all monitors (`--primary-only` to limit).

## 1.0.0 (2026-11-27)

- First version: walk, sit, scratch, stretch and sleep; tray menu; pixel-art fallback cat.
