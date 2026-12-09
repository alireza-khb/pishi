#!/usr/bin/env python3
import sys, os, glob
# Rebuild cat/black/ from the white frames:  python3 tools/make-black-cat.py cat cat/black
# Needs Pillow, numpy and scipy.
import numpy as np
from PIL import Image
from scipy import ndimage

def recolor(path, debug=False):
    closed_eyes = os.path.basename(path).startswith("sleep")
    im = Image.open(path).convert("RGBA")
    a = np.array(im).astype(np.float32)
    rgb, al = a[..., :3] / 255.0, a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    L = rgb @ np.array([0.299, 0.587, 0.114])
    vis = al > 20
    # local mean luminance of the cat only (ignore transparent)
    w = vis.astype(np.float32)
    k = 9
    lm = ndimage.uniform_filter(L * w, k) / np.maximum(ndimage.uniform_filter(w, k), 1e-3)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # hue in degrees
    import colorsys
    hsv = np.array(Image.fromarray(np.uint8(rgb * 255)).convert("HSV")).astype(np.float32) / 255.0
    hue = hsv[..., 0] * 360
    # classes
    bell = vis & (sat > 0.35) & (hue > 30) & (hue < 65) & (mx > 0.35)
    collar = vis & (sat > 0.30) & ((hue < 30) | (hue > 340)) & (mx < 0.62) & ~bell
    clab, cn = ndimage.label(collar, np.ones((3, 3)))
    small_red = np.zeros_like(collar)
    for i in range(1, cn + 1):
        m = clab == i
        if m.sum() < 30:
            small_red |= m
    collar &= ~small_red
    clab, cn = ndimage.label(collar, np.ones((3, 3)))
    if cn > 1:
        sizes = ndimage.sum(collar, clab, range(1, cn + 1))
        main = clab == (1 + int(np.argmax(sizes)))
        near = ndimage.distance_transform_edt(~main) <= 10
        keep = np.isin(clab, np.unique(clab[near & collar]))
        small_red |= collar & ~keep
        collar &= keep
    pink_bright = vis & (sat > 0.18) & ((hue < 30) | (hue > 320)) & (mx >= 0.62)
    pink = small_red | pink_bright
    inner = ndimage.binary_erosion(al > 250, np.ones((5, 5)))
    eye = inner & (L < 0.45) & (lm - L > 0.22) & ~collar & ~bell
    # only the cat itself (largest blob) is recoloured; e.g. the butterfly stays
    lab, n = ndimage.label(vis)
    if n > 1:
        sizes = ndimage.sum(vis, lab, range(1, n + 1))
        catmask = lab == (1 + int(np.argmax(sizes)))
        # include faint fringe pixels next to the cat
        catmask |= (al <= 20) & ndimage.binary_dilation(catmask, np.ones((3, 3)))
    else:
        catmask = np.ones_like(vis)
    # fur: everything else -> dark tone curve preserving shading
    t = np.clip((L - 0.35) / 0.65, 0, 1)
    fur_v = 0.045 + 0.20 * t ** 1.6          # 0.045 .. 0.245
    tint = np.array([0.96, 0.98, 1.08])      # slight cool sheen
    fur = np.clip(fur_v[..., None] * tint, 0, 1)
    out = fur.copy()
    # inner ears / nose: dusky pink
    pk = np.stack([0.30 * L + 0.07, 0.20 * L + 0.05, 0.22 * L + 0.06], -1)
    out[pink] = pk[pink]
    # collar: make a clear red, shading from original
    cv = np.clip(mx * 1.5, 0, 1)
    cl = np.stack([0.80 * cv + 0.10, 0.12 * cv, 0.12 * cv], -1)
    out[collar] = cl[collar]
    out[bell] = rgb[bell]
    # eyes: amber-green, darker where original was darkest (pupil)
    d = np.clip((0.45 - L) / 0.35, 0, 1)
    ey = np.stack([0.80 - 0.65 * d, 0.72 - 0.50 * d, 0.18 - 0.12 * d], -1)
    out[~catmask] = rgb[~catmask]
    eye &= catmask
    # eyes sit near the ears/nose; drop dark creases elsewhere on the body
    pinkc = pink_bright & catmask
    if pinkc.any() and not closed_eyes:
        dist = ndimage.distance_transform_edt(~pinkc)
        eye &= (dist <= 26) & (dist >= 4)
    else:
        eye[:] = False
    elab, en = ndimage.label(eye, np.ones((3, 3)))
    if en:
        sz = ndimage.sum(eye, elab, range(1, en + 1))
        for i in range(1, en + 1):
            if sz[i - 1] < 6 or sz[i - 1] < 0.4 * sz.max():
                eye[elab == i] = False
    if eye.any():
        m = ndimage.gaussian_filter(eye.astype(np.float32), 0.6)
        m = np.clip(m * 1.5, 0, 1) * inner
        dd = ndimage.gaussian_filter(d, 0.6)
        base = np.array([0.80, 0.68, 0.17])
        eyc = base * (1 - 0.75 * dd[..., None] ** 1.5)
        out = out * (1 - m[..., None]) + eyc * m[..., None]
    # pixels that were tagged earlier but are no longer eyes go back to fur

    res = np.dstack([np.clip(out, 0, 1) * 255, al]).astype(np.uint8)
    if debug:
        dbg = np.zeros_like(res); dbg[..., 3] = 255
        dbg[vis, :3] = 60
        dbg[eye] = [255, 255, 0, 255]; dbg[collar] = [255, 0, 0, 255]
        dbg[pink] = [255, 0, 255, 255]; dbg[bell] = [0, 255, 0, 255]
        return Image.fromarray(res), Image.fromarray(dbg)
    return Image.fromarray(res)

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, "*.png"))):
        recolor(p).save(os.path.join(dst, os.path.basename(p)), optimize=True)
