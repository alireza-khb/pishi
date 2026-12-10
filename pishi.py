#!/usr/bin/env python3
"""
Pishi - a little cat that walks around your Linux desktop.

It wanders to random spots, chases your mouse pointer now and then,
sits down, stretches, and lies down for naps.

If a `cat/` folder of frames sits next to this file, those are used
(walk, sit, stretch and sleep cycles). `cat/black/` holds the same frames
recoloured as a black cat (--coat black, or "Add a black cat" in the tray). Otherwise, or with --style pixel,
a small built-in pixel-art cat is drawn instead. The cat lives in a tiny, frameless,
always-on-top window that ignores mouse clicks, so it never gets in
your way.

Quit from the tray icon, with Ctrl+C in the terminal, or `pkill -f pishi.py`.

Works with PySide6, PyQt5 or PySide2 (whichever is installed).
"""

import argparse
import json
from collections import deque
import math
import os
import random
import signal
import sys
import time

# ---------------------------------------------------------------------------
# Wayland note: native Wayland does not let apps place their own windows or
# keep them on top, so we run through XWayland unless the user says otherwise.
# ---------------------------------------------------------------------------
if os.environ.get("WAYLAND_DISPLAY") and "QT_QPA_PLATFORM" not in os.environ:
    os.environ["QT_QPA_PLATFORM"] = "xcb"

try:
    from PySide6.QtCore import Qt, QTimer, QPoint, QRect
    from PySide6.QtGui import (QColor, QCursor, QFont, QIcon, QPainter,
                               QPixmap, QRegion, QAction, QTransform)
    from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget
    QT_API = "PySide6"
except ImportError:
    try:
        from PyQt5.QtCore import Qt, QTimer, QPoint, QRect
        from PyQt5.QtGui import (QColor, QCursor, QFont, QIcon, QPainter,
                                 QPixmap, QRegion, QTransform)
        from PyQt5.QtWidgets import (QAction, QApplication, QMenu,
                                     QSystemTrayIcon, QWidget)
        QT_API = "PyQt5"
    except ImportError:
        try:
            from PySide2.QtCore import Qt, QTimer, QPoint, QRect
            from PySide2.QtGui import (QColor, QCursor, QFont, QIcon, QPainter,
                                       QPixmap, QRegion, QTransform)
            from PySide2.QtWidgets import (QAction, QApplication, QMenu,
                                           QSystemTrayIcon, QWidget)
            QT_API = "PySide2"
        except ImportError:
            sys.exit("pishi needs Qt for Python. Install one of:\n"
                     "  pip install PySide6\n"
                     "  sudo apt install python3-pyqt5      (Debian/Ubuntu)\n"
                     "  sudo dnf install python3-qt5        (Fedora)\n"
                     "  sudo pacman -S python-pyqt5         (Arch)")


# ---------------------------------------------------------------------------
# Sprites: hand-drawn pixel art, one character per pixel. All frames face
# right; left-facing frames are mirrored at load time.
#   .  transparent     k  outline      o  fur        d  darker stripes
#   w  white           p  pink nose    g  eye
# ---------------------------------------------------------------------------
SPRITES = {
    "run1": [
        "....................",
        "..............k...k.",
        ".............kok.kok",
        "k...........koooooook",
        "kk..........kogooogok",
        ".kk.........koooopook",
        "..kkkkkkkkkkkoowwwok.",
        "..kodooddooddoowwk...",
        "..koooooooooooowk....",
        "...kowwwwwwwwwok.....",
        "..kok.kkkkkkkk.kok...",
        ".kok...........kok...",
        ".kk.............kk...",
    ],
    "run2": [
        "....................",
        "..............k...k.",
        "k............kok.kok",
        "kk..........koooooook",
        ".kk.........kogooogok",
        "..k.........koooopook",
        "..kkkkkkkkkkkoowwwok.",
        "..kodooddooddoowwk...",
        "..koooooooooooowk....",
        "...kowwwwwwwwwok.....",
        "....kokkkkkkkkok.....",
        ".....kok...kok.......",
        ".....kk....kk........",
    ],
    "sit": [
        "....................",
        "..........k...k.....",
        ".........kok.kok....",
        ".........kooooook...",
        ".........kogoogok...",
        ".........kooopook...",
        "..........kowwok....",
        ".........kodwwdok...",
        "........koodwwdook..",
        "........kooowwoook..",
        "..kkkkkkkooowwoook..",
        ".koooooookwwkkwwk...",
        "..kkkkkkk.kk..kk....",
    ],
    "lick": [
        "....................",
        "..........k...k.....",
        ".........kok.kok....",
        ".........kooooook...",
        ".........kokooko....",
        ".........kooopook...",
        "..........kowpok....",
        ".........kodwwwk....",
        "........koodwwwk....",
        "........kooowwok....",
        "..kkkkkkkooowwoook..",
        ".koooooookwwkkwwk...",
        "..kkkkkkk.kk..kk....",
    ],
    "sleep1": [
        ".....................",
        ".....................",
        ".....................",
        ".....................",
        ".....................",
        "..............k...k..",
        ".....kkkkkkkkkok.kok.",
        "....koddoddoddooooook",
        "...koooooooooookkokkk",
        "..koooooooooooooooopk",
        "..kowwwwwwwwwwwwwwok.",
        ".kkkoooooooookkkkkk..",
        "..kkkkkkkkkkk........",
    ],
    "sleep2": [
        ".....................",
        ".....................",
        ".....................",
        ".....................",
        ".....................",
        "....................",
        ".....kkkkkkkkkkk..k..",
        "....koddoddoddkok.kok",
        "...koooooooooookkokkk",
        "..koooooooooooooooopk",
        "..kowwwwwwwwwwwwwwok.",
        ".kkkoooooooookkkkkk..",
        "..kkkkkkkkkkk........",
    ],
}

PALETTES = {
    "ginger": {"k": "#2b1a12", "o": "#f08a2c", "d": "#c4621a", "w": "#fff4e6",
               "p": "#ff8fa3", "g": "#3fbf5a"},
    "grey":   {"k": "#1e2126", "o": "#8d97a5", "d": "#646d7a", "w": "#f2f4f7",
               "p": "#ff9fb0", "g": "#f2c94c"},
    "black":  {"k": "#000000", "o": "#2a2a33", "d": "#1a1a20", "w": "#3c3c48",
               "p": "#ff8fa3", "g": "#9be15d"},
    "cream":  {"k": "#4a3424", "o": "#f3dcb4", "d": "#d9b98a", "w": "#ffffff",
               "p": "#f28aa0", "g": "#4aa3df"},
}

SPRITE_W = max(len(r) for f in SPRITES.values() for r in f)
SPRITE_H = max(len(f) for f in SPRITES.values())
ZZ_SPACE = 6  # extra sprite-pixels above/right of the cat for the "z z" bubble


def render_frame(rows, palette, scale, mirror):
    """Turn an ASCII frame into a QPixmap (transparent background)."""
    w, h = SPRITE_W + ZZ_SPACE, SPRITE_H + ZZ_SPACE
    pm = QPixmap(w * scale, h * scale)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    for y, row in enumerate(rows):
        row = row.ljust(SPRITE_W, ".")[:SPRITE_W]
        if mirror:
            row = row[::-1]
        for x, ch in enumerate(row):
            if ch == "." or ch not in palette:
                continue
            p.fillRect(x * scale,
                       (y + ZZ_SPACE) * scale, scale, scale,
                       QColor(palette[ch]))
    p.end()
    return pm


HERE = os.path.dirname(os.path.abspath(__file__))
FRAME_DIR = os.path.join(HERE, "cat")
ANIMS = ("walk", "sit", "stretch", "sleep")
OPTIONAL_ANIMS = ("scratch", "play", "sleeploop", "run")
GESTURES = ("scratch", "play", "stretch", "sleep")   # things a sitting cat can do


def load_config():
    """Optional cat/config.json: {"frame_ms": 100, "walk_fps": 10, "walk_stride": 100}
    (walk_stride = ground covered by one walk cycle, in frame pixels)."""
    try:
        with open(os.path.join(FRAME_DIR, "config.json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


COATS = ("white", "black")   # white = cat/, black = cat/black/
SETTINGS = os.path.join(os.environ.get("XDG_CONFIG_HOME") or
                        os.path.expanduser("~/.config"), "pishi", "settings.json")


def load_settings():
    try:
        with open(SETTINGS) as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_settings(**changes):
    data = load_settings()
    data.update(changes)
    try:
        os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
        with open(SETTINGS, "w") as f:
            json.dump(data, f)
    except OSError:
        pass


def coat_dir(coat):
    return FRAME_DIR if coat == "white" else os.path.join(FRAME_DIR, coat)


def load_photo_frames(size, coat="white"):
    """Load cat/<anim><n>.png frames (cat/<coat>/ for other coats).
    Returns {anim: [QPixmap, ...]} or None."""
    frame_dir = coat_dir(coat)
    if not os.path.isdir(frame_dir):
        frame_dir = FRAME_DIR
    if not os.path.isdir(frame_dir):
        return None
    anims = {}
    for name in ANIMS + OPTIONAL_ANIMS:
        frames, n = [], 1
        while os.path.exists(os.path.join(frame_dir, f"{name}{n}.png")):
            pm = QPixmap(os.path.join(frame_dir, f"{name}{n}.png"))
            if size != 1.0:
                pm = pm.scaled(int(pm.width() * size), int(pm.height() * size),
                               Qt.KeepAspectRatio, Qt.SmoothTransformation)
            frames.append(pm)
            n += 1
        if not frames:
            if name in OPTIONAL_ANIMS:
                continue
            return None
        anims[name] = frames
    return anims


def load_pixel_frames(color, scale):
    f = lambda n: render_frame(SPRITES[n], PALETTES[color], scale, False)
    sit, lick = f("sit"), f("lick")
    return {
        "walk": [f("run1"), f("run2")],
        "sit": [sit],
        "stretch": [sit, lick, sit, lick, sit, lick, sit],
        "scratch": [sit, lick, lick, sit, lick, lick, sit],
        "sleep": [f("sleep1")],
        "_snore": [f("sleep1"), f("sleep2")],
    }


def mirrored(pm):
    return pm.transformed(QTransform().scale(-1, 1))


class Cat(QWidget):
    TICK_MS = 33  # ~30 fps

    def __init__(self, args):
        flags = (Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint |
                 Qt.Tool | Qt.X11BypassWindowManagerHint)
        if not args.clickable:
            flags |= Qt.WindowTransparentForInput
        super().__init__(None, flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle("Pishi")
        self.args = args

        anims = None if args.style == "pixel" else load_photo_frames(0.55 * args.size, args.coat)
        self.photo = anims is not None
        if not self.photo:
            anims = load_pixel_frames(args.color, max(1, round(3 * args.size)))
        # Frames are drawn facing right; make left-facing copies.
        self.anims = {name: {False: fr, True: [mirrored(p) for p in fr]}
                      for name, fr in anims.items()}

        # Ticks per animation frame, and walking speed in px per tick.
        self.period = {"walk": 3, "sit": 3, "stretch": 4, "sleep": 4, "scratch": 2}
        if not self.photo:
            self.period = {"walk": 4, "sit": 4, "stretch": 6, "sleep": 4, "scratch": 5}
        else:  # one walk cycle takes ~0.7 s whether there are 7 or 24 frames
            self.period["walk"] = max(1, round(21 / len(anims["walk"])))
        cfg = load_config() if self.photo else {}
        if "frame_ms" in cfg:   # play every clip at its own recorded speed
            per = max(1, round(cfg["frame_ms"] / self.TICK_MS))
            self.period = {k: per for k in ("walk", "sit", "stretch", "sleep",
                                            "scratch", "play", "sleeploop")}
        self.period.setdefault("play", 3)
        self.period.setdefault("sleeploop", 3)
        self.walk_phase = 0.0
        # Walking is paced by the frames: the legs play at a steady frame rate
        # and the cat moves exactly one stride per full cycle, so it never
        # slides or rushes. --speed scales this rate (1 = default).
        n_walk = len(anims["walk"])
        base = 7.5 if not self.photo else (16.0 if n_walk >= 24 else n_walk / 1.15)
        base = cfg.get("walk_fps", base)
        self.walk_fps = base * (args.speed or 1.0)

        first = self.anims["walk"][False][0]
        self.w, self.h = first.width(), first.height()
        self.stride = self.w * (0.65 if self.photo else 0.6)
        if "walk_stride" in cfg:
            self.stride = cfg["walk_stride"] * 0.55 * args.size
        # Running (optional "run" frames): used for long drags, same idea as
        # walking but with a gallop cycle and a longer stride.
        self.run_fps = cfg.get("run_fps", 10) * (args.speed or 1.0)
        self.run_stride = cfg.get("run_stride", self.stride * 3) * 0.55 * args.size
        self.can_run = "run" in self.anims and getattr(args, "run", True)
        self.run_dist = max(450, 3 * self.w)   # drags longer than this run
        self.run_phase = 0.0
        self.gestures = [g for g in GESTURES
                         if g in self.anims or g in ("stretch", "sleep")]
        self.click_i = 0
        self.menu_hook = None   # set by main(): shows the right-click menu
        self.resize(self.w, self.h)
        self.masks = {}
        self.zz_cache = {}

        a = self.area()
        self.x, self.y = float(a.center().x()), float(a.center().y())
        self.left = False
        self.ticks = 0
        self.actions = deque()
        self.action = None
        self.chasing = False
        self.target = None
        self.last_cursor = QCursor.pos()
        self.pm = None
        self.snoring = False
        self.posture = "sitting"      # standing | sitting | lying
        self.press_pos = None         # where a mouse press started
        self.just_stretched = False
        self.just_scratched = False
        self.dragging = False
        self.drag_last, self.drag_dist, self.drag_time = None, 0.0, 0.0
        if args.clickable:
            self.setCursor(Qt.OpenHandCursor)

        self.queue_sitting(random.randint(30, 90))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step)
        self.timer.start(self.TICK_MS)

    # -- geometry -----------------------------------------------------------
    def screens(self):
        """Usable area of every monitor (or only the primary one)."""
        app = QApplication.instance()
        if self.args.primary_only:
            return [app.primaryScreen().availableGeometry()]
        return [s.availableGeometry() for s in app.screens()] or \
            [app.primaryScreen().availableGeometry()]

    def area(self):
        rect = QRect()
        for r in self.screens():
            rect = rect.united(r)
        return rect

    def screen_at(self, x, y):
        """The monitor containing (x, y), or the nearest one."""
        best, best_d = None, None
        for r in self.screens():
            cx = min(max(x, r.left()), r.right())
            cy = min(max(y, r.top()), r.bottom())
            d = (cx - x) ** 2 + (cy - y) ** 2
            if best is None or d < best_d:
                best, best_d = r, d
        return best

    def place(self):
        # Feet must be on some monitor (they can cross from one to the next);
        # only the outer edges of the whole desktop keep the cat fully visible.
        r = self.screen_at(self.x, self.y)
        self.x = min(max(self.x, r.left()), r.right())
        self.y = min(max(self.y, r.top() + self.h), r.bottom())
        a = self.area()
        self.x = min(max(self.x, a.left() + self.w / 2), a.right() - self.w / 2)
        self.move(int(self.x - self.w / 2), int(self.y - self.h))

    def feet(self):
        return QPoint(int(self.x), int(self.y))

    def reachable(self, pt):
        """Clamp a point to where the cat's feet can actually go."""
        r = self.screen_at(pt.x(), pt.y())
        a = self.area()
        x = min(max(pt.x(), r.left()), r.right())
        x = min(max(x, a.left() + self.w / 2), a.right() - self.w / 2)
        y = min(max(pt.y(), r.top() + self.h), r.bottom())
        return QPoint(int(x), int(y))

    # -- action queue -------------------------------------------------------
    # An action is a dict: {"do": "play"|"hold"|"walk", "ends": posture, ...}
    ENDS = {("sit", False): "sitting", ("sit", True): "standing",
            ("stretch", False): "standing", ("stretch", True): "standing",
            ("sleep", False): "lying", ("sleep", True): "sitting",
            ("scratch", False): "sitting", ("scratch", True): "sitting",
            ("play", False): "standing", ("play", True): "standing"}

    def play(self, anim, reverse=False):
        n = len(self.anims[anim][False])
        order = list(range(n))[::-1] if reverse else list(range(n))
        if anim == "scratch" and n == 24:
            # raise paws, scratch hard three times, then settle back down
            order = list(range(12)) + list(range(8, 12)) * 2 + list(range(12, 24))
        self.actions.append({"do": "play", "anim": anim, "order": order, "i": 0,
                             "ends": self.ENDS[(anim, reverse)]})

    def hold(self, anim, index, ticks, kind, stay=False):
        ends = {"sitting": "sitting", "sleeping": "lying", "standing": "standing"}[kind]
        self.actions.append({"do": "hold", "anim": anim, "index": index,
                             "ticks": ticks, "kind": kind, "stay": stay,
                             "ends": ends})

    def queue_sitting(self, ticks, stay=False):
        self.hold("sit", -1, ticks, "sitting", stay)

    def queue_walk(self, target=None, pace=1.0, run=False):
        self.actions.append({"do": "walk", "target": target, "ends": "standing",
                             "pace": pace, "run": run})

    def go_posture(self, want):
        """Queue the animations that take the cat from its posture to `want`."""
        have = self.posture
        if have == want:
            return
        if have == "lying":
            self.play("sleep", reverse=True)        # -> sitting
            have = "sitting"
        if have == "sitting" and want == "standing":
            self.play("sit", reverse=True)
        elif have == "sitting" and want == "lying":
            self.play("sleep")
        elif have == "standing":
            self.play("sit")
            if want == "lying":
                self.play("sleep")

    def interrupt(self):
        self.actions.clear()
        self.action = None

    def pick_target(self):
        cur = QCursor.pos()
        rects = self.screens()
        if self.args.chase and random.random() < 0.4 and \
                any(r.contains(cur) for r in rects):
            self.chasing = True
            return cur
        self.chasing = False
        # pick a monitor (bigger ones more often), then a spot on it
        r = random.choices(rects, weights=[r.width() * r.height() for r in rects])[0]
        m = self.w // 2
        return QPoint(random.randint(r.left() + m, max(r.left() + m, r.right() - m)),
                      random.randint(r.top() + self.h, max(r.top() + self.h, r.bottom())))

    def gesture(self, name, stay=False, nap_ticks=None):
        """Queue one gesture, starting and ending in a sitting pose."""
        if name == "scratch":
            self.play("scratch")
        elif name in ("play", "stretch"):
            self.play("sit", reverse=True)         # stand up
            self.play(name)
            self.play("sit")                       # and sit back down
        elif name == "sleep":
            self.play("sleep")
            self.hold("sleep", -1, nap_ticks or random.randint(300, 750),
                      "sleeping", stay)
            self.play("sleep", reverse=True)
        self.queue_sitting(random.randint(150, 360), stay=stay)

    def decide_after_sitting(self):
        if not self.args.wander:
            # Stay put: keep sitting, or do one of the gestures now and then.
            options = ["sit"] + self.gestures
            weights = [3] + [2] * len(self.gestures)
            pick = random.choices(options, weights=weights)[0]
            if pick == "sit":
                self.queue_sitting(random.randint(120, 300))
            else:
                self.gesture(pick)
            return
        r = random.random()
        if r < 0.12 and "scratch" in self.anims:
            self.play("scratch")
            self.queue_sitting(random.randint(30, 90))
            return
        r = random.random()
        if r < 0.5:
            self.play("sit", reverse=True)
            self.queue_walk()
        elif r < 0.72:
            self.play("sit", reverse=True)
            self.play("stretch")
            self.queue_walk()
        else:
            self.play("sleep")
            self.hold("sleep", -1, random.randint(240, 600), "sleeping")
            self.play("sleep", reverse=True)
            self.queue_sitting(random.randint(20, 50))

    # -- main loop ----------------------------------------------------------
    def step(self):
        self.ticks += 1
        cur = QCursor.pos()
        moved = (cur - self.last_cursor).manhattanLength() > 40
        if moved:
            self.last_cursor = cur

        if self.action is None:
            if not self.actions:
                self.queue_sitting(random.randint(40, 120))
            self.action = self.actions.popleft()
            self.posture = self.action["ends"]
            if self.action["do"] == "walk":
                if self.action["target"] is not None:
                    self.chasing = False
                    self.target = self.action["target"]
                else:
                    self.target = self.pick_target()
        act = self.action
        self.snoring = False

        if act["do"] == "play":
            pm_list = self.anims[act["anim"]][self.left]
            pm = pm_list[act["order"][act["i"]]]
            act["t"] = act.get("t", 0.0) + act.get("pace", 1.0)
            if act["t"] >= self.period[act["anim"]]:
                act["t"] -= self.period[act["anim"]]
                act["i"] += 1
                if act["i"] >= len(act["order"]):
                    self.action = None
        elif act["do"] == "hold":
            frames = self.anims[act["anim"]][self.left]
            pm = frames[act["index"]]
            act["ticks"] -= 1
            if act["kind"] == "sleeping":
                self.snoring = True
                if "sleeploop" in self.anims:     # breathing, played back and forth
                    loop = self.anims["sleeploop"][self.left]
                    n = len(loop)
                    seq_len = max(1, 2 * n - 2)
                    j = (self.ticks // self.period["sleeploop"]) % seq_len
                    pm = loop[j if j < n else seq_len - j]
                elif "_snore" in self.anims:
                    snore = self.anims["_snore"][self.left]
                    pm = snore[(self.ticks // 24) % len(snore)]
                near = (cur - self.feet()).manhattanLength() < self.w // 2
                if self.args.chase and near and not self.args.clickable \
                        and not act["stay"]:
                    act["ticks"] = 0  # pointer woke the cat
            if act["kind"] == "sitting" and self.args.chase and moved \
                    and not act["stay"] and not self.dragging \
                    and random.random() < 0.12:
                self.interrupt()
                self.play("sit", reverse=True)
                self.queue_walk()
                self.action = self.actions.popleft()
            elif act["ticks"] <= 0:
                self.action = None
                if act["kind"] == "sitting":
                    self.decide_after_sitting()
                elif act["kind"] == "standing":
                    if self.args.wander:
                        self.queue_walk()
                    else:
                        self.play("sit")
                        self.queue_sitting(random.randint(150, 360))
        else:  # walk
            if self.chasing:
                self.target = cur
            self.target = self.reachable(self.target)
            dx, dy = self.target.x() - self.x, self.target.y() - self.y
            dist = math.hypot(dx, dy)
            if abs(dx) > 3:
                self.left = dx < 0
            # Run while far away, drop back to a walk for the last stretch.
            running = self.can_run and self.action.get("run") \
                and dist > self.stride * 1.2
            if running:
                frames = self.anims["run"][self.left]
                step = self.run_fps * self.TICK_MS / 1000.0
                speed = step * self.run_stride / len(frames)
                self.run_phase += step
                pm = frames[int(self.run_phase) % len(frames)]
            else:
                self.action["run"] = False
                frames = self.anims["walk"][self.left]
                step = self.walk_fps * self.TICK_MS / 1000.0     # frames per tick
                speed = step * self.stride / len(frames)          # px per tick
                self.walk_phase += min(1.0, dist / speed) * step if speed else 0
                pm = frames[int(self.walk_phase) % len(frames)]
            if dist <= speed:
                self.x, self.y = self.target.x(), self.target.y()
                self.action = None
                self.play("sit")
                self.queue_sitting(random.randint(60, 200))
            else:
                self.x += dx / dist * speed
                self.y += dy / dist * speed

        self.place()
        self.show_frame(pm)

    # -- drawing ------------------------------------------------------------
    def with_zz(self, pm, bob):
        """Return a copy of a sleeping frame with a 'z Z' just above its head."""
        key = ("zz", pm.cacheKey(), bob)
        if key not in self.zz_cache:
            out = QPixmap(pm)
            box = QRegion(self.tight_mask(pm)).boundingRect()
            s = max(7, int(self.h / 8))
            # head is at the top-right of a right-facing sleeper (top-left if mirrored)
            if self.left:
                x0 = box.left() - int(s * 0.2)
            else:
                x0 = box.right() - int(s * 2.0)
            y0 = box.top() - int(s * 0.1)
            p = QPainter(out)
            p.setRenderHint(QPainter.TextAntialiasing, False)
            p.setPen(QColor("#5866f0"))
            f = QFont("Sans")
            f.setBold(True)
            for i, (ch, size) in enumerate((("z", 0.8), ("Z", 1.1))):
                f.setPixelSize(int(s * size))
                p.setFont(f)
                x = x0 + i * s * (-0.9 if self.left else 0.9)
                y = y0 - i * s * 0.8 - ((bob + i) % 2) * s * 0.25
                p.drawText(int(x), int(max(y, s * 1.2)), ch)
            p.end()
            self.zz_cache[key] = out
        return self.zz_cache[key]

    @staticmethod
    def tight_mask(pm):
        """Mask that drops the faint soft edge (alpha below ~85%), so the cat
        has no dark fringe on desktops without a compositor."""
        img = pm.copy()
        p = QPainter(img)
        p.setCompositionMode(QPainter.CompositionMode_DestinationIn)
        p.drawPixmap(0, 0, pm)   # alpha -> alpha^2
        p.drawPixmap(0, 0, img.copy())  # -> alpha^4
        p.end()
        return img.mask()

    def show_frame(self, pm):
        if self.snoring:
            pm = self.with_zz(pm, (self.ticks // 15) % 2)
        if pm is self.pm:
            return
        self.pm = pm
        key = pm.cacheKey()
        if key not in self.masks:
            self.masks[key] = QRegion(self.tight_mask(pm))
        self.setMask(self.masks[key])
        self.update()

    def paintEvent(self, _event):
        if self.pm is None:
            return
        p = QPainter(self)
        p.setCompositionMode(QPainter.CompositionMode_Source)
        p.fillRect(self.rect(), Qt.transparent)
        p.setCompositionMode(QPainter.CompositionMode_SourceOver)
        p.drawPixmap(0, 0, self.pm)
        p.end()

    # -- mouse: click to change posture, drag to send the cat somewhere ------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.press_pos = QCursor.pos()
            self.dragging = False
            self.drag_last = (time.monotonic(), self.press_pos)
            self.drag_dist = 0.0   # pointer path length while moving
            self.drag_time = 0.0   # time spent moving (pauses don't count)

    def mouseMoveEvent(self, _event):
        if self.press_pos is None:
            return
        cur = QCursor.pos()
        now = time.monotonic()
        t0, p0 = self.drag_last
        step = math.hypot(cur.x() - p0.x(), cur.y() - p0.y())
        if step > 0:
            self.drag_dist += step
            self.drag_time += min(now - t0, 0.1)
        self.drag_last = (now, cur)
        if not self.dragging and (cur - self.press_pos).manhattanLength() > 12:
            self.dragging = True
            self.setCursor(Qt.ClosedHandCursor)
        if self.dragging and abs(cur.x() - self.x) > 3:
            self.left = cur.x() < self.x   # look toward the pointer

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton or self.press_pos is None:
            return
        self.press_pos = None
        if self.dragging:
            self.dragging = False
            self.setCursor(Qt.OpenHandCursor)
            self.walk_to(QCursor.pos())
        else:
            self.next_posture()

    def drag_pace(self):
        """Faster drag -> faster cat. ~350 px/s of dragging = normal walk;
        a slow drag gives a stroll (0.5x), a quick flick a sprint (up to 4x)."""
        if self.drag_time <= 0:
            return 1.0
        v = self.drag_dist / self.drag_time
        return min(4.0, max(0.5, v / 350.0))

    def walk_to(self, point, pace=1.0):
        """Get up if needed and walk to `point` (the cat's feet end there)."""
        self.interrupt()
        self.go_posture("standing")
        for a in self.actions:          # a hurried cat also gets up faster
            a["pace"] = max(1.0, pace)
        target = self.reachable(point)
        far = (target - self.feet()).manhattanLength() > self.run_dist
        self.queue_walk(target, pace, run=far)

    def next_posture(self):
        """Click: walking/standing -> sit; sitting -> next gesture
        (scratch, play, stretch, sleep - whichever exist); asleep -> wake up."""
        walking = self.action is not None and self.action["do"] == "walk"
        self.interrupt()
        if walking or self.posture == "standing":
            self.go_posture("sitting")
            self.queue_sitting(random.randint(300, 450), stay=True)
        elif self.posture == "sitting":
            name = self.gestures[self.click_i % len(self.gestures)]
            self.click_i += 1
            self.gesture(name, stay=True,
                         nap_ticks=random.randint(450, 900) if name == "sleep" else None)
        else:                                  # lying -> wake up and sit
            self.go_posture("sitting")
            self.queue_sitting(random.randint(300, 450), stay=True)

    def set_coat(self, coat):
        """Swap this cat's fur colour on the fly (photo cats only)."""
        if not self.photo or coat == self.args.coat:
            return
        anims = load_photo_frames(0.55 * self.args.size, coat)
        if not anims:
            return
        self.args.coat = coat
        self.anims = {name: {False: fr, True: [mirrored(p) for p in fr]}
                      for name, fr in anims.items()}
        self.masks.clear()
        self.zz_cache.clear()
        self.pm = None

    def set_size(self, size):
        """Make this cat bigger or smaller on the fly; its feet stay put."""
        if abs(size - self.args.size) < 1e-6:
            return
        if self.photo:
            anims = load_photo_frames(0.55 * size, self.args.coat)
        else:
            anims = load_pixel_frames(self.args.color, max(1, round(3 * size)))
        if not anims:
            return
        k = size / self.args.size
        self.args.size = size
        self.anims = {name: {False: fr, True: [mirrored(p) for p in fr]}
                      for name, fr in anims.items()}
        first = self.anims["walk"][False][0]
        self.w, self.h = first.width(), first.height()
        self.stride *= k
        self.run_stride *= k
        self.run_dist = max(450, 3 * self.w)
        self.masks.clear()
        self.zz_cache.clear()
        self.pm = None
        self.clearMask()
        self.resize(self.w, self.h)
        self.place()

    def contextMenuEvent(self, event):
        """Right-click on a cat: change its colour or send it away."""
        if self.menu_hook:
            self.menu_hook(self, event.globalPos())

    def do_gesture(self, name):
        self.interrupt()
        self.go_posture("sitting")
        self.gesture(name, stay=True)

    def nap(self):
        self.interrupt()
        self.go_posture("sitting")
        self.play("sleep")
        self.hold("sleep", -1, 600, "sleeping")
        self.play("sleep", reverse=True)
        self.queue_sitting(30)


def app_icon():
    """The Pishi icon from icons/ next to this file (or installed), or None."""
    here = os.path.dirname(os.path.abspath(__file__))
    icon = QIcon()
    for z in (16, 24, 32, 48, 64, 128, 256):
        path = os.path.join(here, "icons", "hicolor", f"{z}x{z}", "apps", "pishi.png")
        if os.path.exists(path):
            icon.addFile(path)
    if icon.isNull():
        icon = QIcon.fromTheme("pishi")
    return None if icon.isNull() else icon


class Cats:
    """All the cats on screen, plus the menus that add, recolour and remove them.
    The coats of the cats are remembered for next time."""

    def __init__(self, app, args):
        self.app, self.args, self.list = app, args, []
        self.tray = None

    def __iter__(self):
        return iter(self.list)

    def __len__(self):
        return len(self.list)

    def __getitem__(self, i):
        return self.list[i]

    def remember(self):
        if self.list and self.list[0].photo:
            save_settings(coats=[c.args.coat for c in self.list])
        save_settings(size=self.args.size)

    SIZES = (("Small", 0.7), ("Medium", 1.0), ("Large", 1.4), ("Extra large", 1.8))

    def resize_all(self, size):
        size = min(3.0, max(0.4, size))
        self.args.size = size
        for c in self.list:
            c.set_size(size)
        self.remember()

    def size_menu(self, menu):
        sub = menu.addMenu("Size")
        sub.addAction("Bigger").triggered.connect(
            lambda: self.resize_all(round(self.args.size * 1.2, 2)))
        sub.addAction("Smaller").triggered.connect(
            lambda: self.resize_all(round(self.args.size / 1.2, 2)))
        sub.addSeparator()
        for label, size in self.SIZES:
            act = sub.addAction(label)
            act.setCheckable(True)
            act.setChecked(abs(self.args.size - size) < 0.01)
            act.triggered.connect(lambda _=False, z=size: self.resize_all(z))

    def add(self, coat=None, color=None, remember=True):
        a = argparse.Namespace(**vars(self.args))
        if coat:
            a.coat = coat
        if color:
            a.color = color
        c = Cat(a)
        c.menu_hook = self.cat_menu
        if self.list:  # stand next to the others, not on top of them
            c.x += random.randint(-250, 250)
        c.place()
        c.show()
        self.list.append(c)
        if remember:
            self.remember()
        return c

    def remove(self, cat):
        """Send a cat away. Sending the last one away quits Pishi."""
        if cat not in self.list:
            return
        if len(self.list) == 1:
            self.app.quit()
            return
        self.list.remove(cat)
        cat.hide()
        cat.deleteLater()
        self.remember()

    def recolour(self, cat, coat):
        cat.set_coat(coat)
        self.remember()

    def coats_menu(self, menu, cat=None):
        """Add 'Add a white cat', 'Make it black', ... items to `menu`."""
        photo = self.list and self.list[0].photo
        coats = [k for k in COATS if os.path.isdir(coat_dir(k))] if photo else []
        if cat is not None and len(coats) > 1:
            for coat in coats:
                act = menu.addAction(f"Make it {coat}")
                act.setCheckable(True)
                act.setChecked(cat.args.coat == coat)
                act.triggered.connect(lambda _=False, k=coat: self.recolour(cat, k))
            menu.addSeparator()
        elif cat is None and len(coats) > 1:
            sub = menu.addMenu("Cat colour")
            for coat in coats:
                act = sub.addAction(coat.capitalize())
                act.setCheckable(True)
                act.setChecked(all(c.args.coat == coat for c in self.list))
                act.triggered.connect(
                    lambda _=False, k=coat: [self.recolour(c, k) for c in self.list])
        for coat in coats:
            act = menu.addAction(f"Add a {coat} cat")
            act.triggered.connect(lambda _=False, k=coat: self.add(k))
        if cat is not None:
            act = menu.addAction("Send this cat away" if len(self.list) > 1
                                 else "Send Pishi away (quit)")
            act.triggered.connect(lambda: self.remove(cat))
        else:
            for coat in coats:
                mine = [c for c in self.list if c.args.coat == coat]
                if mine and len(self.list) > 1:
                    act = menu.addAction(f"Send the {coat} cat away")
                    act.triggered.connect(lambda _=False, m=mine[-1]: self.remove(m))

    def cat_menu(self, cat, pos):
        menu = QMenu()
        for name, label in (("scratch", "Scratch!"), ("play", "Play with a butterfly"),
                            ("stretch", "Stretch")):
            if name in cat.anims:
                menu.addAction(label).triggered.connect(
                    lambda _=False, n=name: cat.do_gesture(n))
        menu.addAction("Take a nap").triggered.connect(cat.nap)
        menu.addSeparator()
        self.size_menu(menu)
        menu.addSeparator()
        self.coats_menu(menu, cat)
        menu.addSeparator()
        menu.addAction("Quit").triggered.connect(self.app.quit)
        run = getattr(menu, "exec", None) or menu.exec_
        run(pos)

    def make_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return None
        cat = self.list[0]
        icon = app_icon() or QIcon(cat.anims["sit"][False][-1])
        tray = QSystemTrayIcon(icon, self.app)
        menu = QMenu()
        cats = self.list
        args = self.args

        def build():
            menu.clear()
            chase = menu.addAction("Walk around on its own")
            chase.setCheckable(True)
            chase.setChecked(args.wander)

            def set_wander(on):
                args.wander = args.chase = on
                for c in cats:
                    c.args.wander = on
                    c.args.chase = on
            chase.toggled.connect(set_wander)
            for name, label in (("scratch", "Scratch!"), ("play", "Play with a butterfly"),
                                ("stretch", "Stretch")):
                if name in cat.anims:
                    act = menu.addAction(label)
                    act.triggered.connect(lambda _=False, n=name: [c.do_gesture(n) for c in cats])
            menu.addAction("Take a nap").triggered.connect(lambda: [c.nap() for c in cats])
            menu.addSeparator()
            self.size_menu(menu)
            self.coats_menu(menu)
            menu.addSeparator()
            menu.addAction("Quit").triggered.connect(self.app.quit)
        menu.aboutToShow.connect(build)   # rebuilt each time, so it matches the cats
        build()
        tray.setContextMenu(menu)
        tray.setToolTip("Pishi")
        tray.show()
        tray._menu = menu
        self.tray = tray
        return tray


def main():
    ap = argparse.ArgumentParser(description="A cat that walks around your desktop.")
    ap.add_argument("--style", choices=("auto", "pixel"), default="auto",
                    help="'pixel' forces the built-in pixel cat (default: use cat/ frames if present)")
    ap.add_argument("--size", type=float, default=None,
                    help="size multiplier, e.g. 0.7 or 1.5 (default: the size you "
                         "picked last time in the menu, else 1)")
    ap.add_argument("--speed", type=float, default=None,
                    help="walking pace multiplier, e.g. 0.7 slower or 1.5 faster (default 1)")
    ap.add_argument("--coat", choices=COATS + ("both",), default=None,
                    help="white or black cat, or 'both' for one of each "
                         "(default: the cats you had last time, else one white cat)")
    ap.add_argument("--color", choices=sorted(PALETTES), default="ginger",
                    help="coat colour for the pixel cat")
    ap.add_argument("--wander", action="store_true",
                    help="let the cat walk around (and chase the mouse) on its own; "
                         "by default it stays put and only moves when you drag it")
    ap.add_argument("--no-chase", dest="chase", action="store_false",
                    help="with --wander: never chase the mouse pointer")
    ap.add_argument("--primary-only", action="store_true",
                    help="stay on the primary monitor (default: roam over all monitors)")
    ap.add_argument("--all-screens", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--click-through", dest="clickable", action="store_false",
                    help="let clicks pass through the cat (no clicking or dragging it)")
    ap.add_argument("--no-run", dest="run", action="store_false",
                    help="always walk, even for long drags")
    ap.add_argument("--cats", type=int, default=None,
                    help="how many cats (default 1; extra cats take turns being white and black)")
    args = ap.parse_args()
    if not args.wander:
        args.chase = False

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("Pishi")
    if hasattr(app, "setDesktopFileName"):
        app.setDesktopFileName("pishi")
    icon = app_icon()
    if icon:
        app.setWindowIcon(icon)

    signal.signal(signal.SIGINT, lambda *_: app.quit())
    signal.signal(signal.SIGTERM, lambda *_: app.quit())
    keepalive = QTimer()
    keepalive.timeout.connect(lambda: None)
    keepalive.start(250)

    colors = sorted(PALETTES)
    if args.size is None:
        try:
            args.size = min(3.0, max(0.4, float(load_settings().get("size", 1.0))))
        except (TypeError, ValueError):
            args.size = 1.0
    if args.coat is None and args.cats is None:
        # no options given: bring back the cats from last time
        coats = [k for k in load_settings().get("coats", []) if k in COATS][:20]
    else:
        coats = []
    if not coats:
        n = max(1, args.cats or 1)
        coat = args.coat or "white"
        if coat == "both":
            coat, n = "white", max(2, n)
        first = COATS.index(coat)
        # extra cats take turns being white and black
        coats = [COATS[(first + i) % len(COATS)] for i in range(n)]
    args.coat = coats[0]
    cats = Cats(app, args)
    for i, coat in enumerate(coats):
        cats.add(coat, colors[(colors.index(args.color) + i) % len(colors)], remember=False)
    cats.make_tray()

    run = getattr(app, "exec", None) or app.exec_
    sys.exit(run())


if __name__ == "__main__":
    main()
