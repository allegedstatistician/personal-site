"""Mountain and mist, the default article piece. Usage: landscape.py seed out.png tall|wide|large

large: a full-window piece (2400x1780). The heavy massif sits upper right; the left half is
lighter ridges and mist so it can sit under the text clearing."""
import sys
import numpy as np
import cv2
from ink import Canvas, smoothstep

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 3
out = sys.argv[2] if len(sys.argv) > 2 else "out/landscape.png"
mode = sys.argv[3] if len(sys.argv) > 3 else "tall"
W, H = {"tall": (1200, 2400), "wide": (2400, 1100), "large": (2400, 1780)}[mode]
cv = Canvas(W, H, seed=seed)
rng = cv.rng
X = np.arange(W, dtype=np.float32)


def noise1d(n, scale, amp):
    k = max(3, n // scale + 3)
    v = rng.normal(0, 1, k).astype(np.float32)
    up = cv2.resize(v[None, :], (n + 2 * scale, 1), interpolation=cv2.INTER_CUBIC)[0, scale:scale + n]
    return up * amp


def peak(px, top, base, s, p=1.6):
    return base - (base - top) * np.exp(-np.abs((X - px) / s) ** p)


def streaks(sx=16, sy=36):
    n = rng.random((H // sy + 3, W // sx + 3)).astype(np.float32)
    up = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return (up - up.min()) / (up.max() - up.min() + 1e-6)


def mountain(ridge, pigment, fall, edge, texture=0.5, cun=0, dots=0, lean=0.0, fade=None):
    t = cv.yy - ridge[None, :]
    d = cv.wash(t, pigment=pigment, soft=2.5, wobble=6, edge=edge, edge_w=9, gran=0.12, var=0.6)
    d *= np.exp(-np.clip(t, 0, None) / fall)
    if texture:
        d *= (1 - 0.6 * texture) + 0.6 * texture * 1.6 * streaks()
    if fade is not None:
        d *= fade
    cv.add(d)
    # cun: short dry strokes that describe the rock, hanging from the ridge
    xs = rng.uniform(0, W, cun)
    for x in xs:
        xi = int(np.clip(x, 0, W - 1))
        y0 = ridge[xi] + rng.uniform(4, 60)
        slope = (ridge[min(W - 1, xi + 6)] - ridge[max(0, xi - 6)]) / 12
        L = rng.uniform(30, 110)
        ang = np.arctan2(1, slope * 0.8 + lean)
        x1, y1 = x + np.cos(ang) * L * np.sign(slope + 1e-3) * 0.6, y0 + np.sin(ang) * L
        pts = cv.line_pts(x, y0, x1, y1, bow=rng.normal(0, 0.06), wobble=1.2)
        cv.stroke(pts, width=rng.uniform(2.5, 5.5), load=rng.uniform(0.35, 0.7), decay=0.8, dry=1.6, bristles=4,
                  taper=(0.05, 0.4), bleed=0.1, fade=fade)
    # moss dots along the crest
    for _ in range(dots):
        x = rng.uniform(0, W)
        xi = int(np.clip(x, 0, W - 1))
        y = ridge[xi] + rng.uniform(-4, 22)
        if y < 0 or y >= H:
            continue
        r = rng.uniform(2.5, 6.5)
        if fade is not None and fade[int(y), xi] < 0.25:
            continue
        cv.dot(x, y, r, ink=rng.uniform(0.7, 0.95), wet=0.3)


if mode == "tall":
    far = 1560 + noise1d(W, 90, 22) - 120 * np.exp(-((X - 380) / 260) ** 2) - 70 * np.exp(-((X - 980) / 200) ** 2)
    mountain(far, 0.07, 260, 0.06, texture=0.2)
    mid = peak(260, 820, 1420, 300, 1.7) + noise1d(W, 70, 22) + noise1d(W, 25, 6)
    mountain(mid, 0.16, 300, 0.16, texture=0.4, cun=30, dots=40)
    near = np.minimum(peak(790, 330, 1250, 360, 1.5), peak(1120, 540, 1300, 230, 1.7)) \
        + noise1d(W, 60, 30) + noise1d(W, 22, 9)
    mountain(near, 0.34, 420, 0.32, texture=0.55, cun=55, dots=90, lean=0.2)
    fore = 2140 + noise1d(W, 120, 30) - 200 * smoothstep(500, 1200, X)
    mountain(fore, 0.12, 200, 0.12, texture=0.3, cun=18, dots=30)
    mn = cv.fbm(scales=(48, 96, 192, 384))
    mist = np.exp(-((cv.yy - 1330) / 170) ** 2) * (0.45 + 0.5 * mn) + np.exp(-((cv.yy - 1900) / 150) ** 2) * (0.4 + 0.5 * mn)
    cv.lighten(mist)
    # two birds, for scale
    for (bx, by, s) in [(330, 560, 1.0), (395, 610, 0.75)]:
        cv.stroke(cv.line_pts(bx - 16 * s, by - 5 * s, bx, by + 3 * s, bow=0.12), width=3.2 * s, load=0.85, decay=0.3,
                  dry=0.4, bristles=3, taper=(0.1, 0.5))
        cv.stroke(cv.line_pts(bx, by + 3 * s, bx + 18 * s, by - 7 * s, bow=0.12), width=3.2 * s, load=0.85, decay=0.3,
                  dry=0.4, bristles=3, taper=(0.4, 0.2))
elif mode == "large":
    far = 930 + noise1d(W, 130, 30) - 150 * np.exp(-((X - 520) / 300) ** 2) - 110 * np.exp(-((X - 1250) / 240) ** 2)
    mountain(far, 0.065, 260, 0.06, texture=0.2)
    mid = np.minimum(peak(430, 860, 1250, 330, 1.4), peak(1180, 980, 1250, 280, 1.5)) + noise1d(W, 80, 18)
    mountain(mid, 0.13, 280, 0.14, texture=0.4, cun=34, dots=40)
    near = np.minimum.reduce([peak(1880, 250, 2200, 520, 1.5), peak(2230, 470, 2200, 300, 1.7),
                              peak(1520, 720, 2200, 260, 1.6)]) + noise1d(W, 60, 30) + noise1d(W, 22, 9)
    mountain(near, 0.36, 460, 0.33, texture=0.55, cun=70, dots=110, lean=0.2)
    fore = 1690 + noise1d(W, 120, 26) - 230 * smoothstep(1300, 2300, X)
    mountain(fore, 0.13, 220, 0.12, texture=0.3, cun=20, dots=30)
    mn = cv.fbm(scales=(48, 96, 192, 384))
    mist = np.exp(-((cv.yy - 1230) / 150) ** 2) * (0.45 + 0.5 * mn) + np.exp(-((cv.yy - 1600) / 120) ** 2) * (0.35 + 0.5 * mn)
    cv.lighten(np.clip(mist + 0.3 * (1 - smoothstep(300, 1400, cv.xx)) + 0.45 * smoothstep(1350, 1780, cv.yy), 0, 0.95))
    for (bx, by, s) in [(1430, 600, 1.0), (1500, 645, 0.75), (1395, 668, 0.6)]:
        cv.stroke(cv.line_pts(bx - 16 * s, by - 5 * s, bx, by + 3 * s, bow=0.12), width=3.2 * s, load=0.85, decay=0.3,
                  dry=0.4, bristles=3, taper=(0.1, 0.5))
        cv.stroke(cv.line_pts(bx, by + 3 * s, bx + 18 * s, by - 7 * s, bow=0.12), width=3.2 * s, load=0.85, decay=0.3,
                  dry=0.4, bristles=3, taper=(0.4, 0.2))
else:
    far = 820 + noise1d(W, 120, 26) - 160 * np.exp(-((X - 900) / 330) ** 2) - 120 * np.exp(-((X - 1900) / 260) ** 2)
    mountain(far, 0.07, 240, 0.06, texture=0.2)
    mid = np.minimum(peak(520, 430, 1000, 330, 1.35), peak(1550, 520, 1000, 300, 1.4)) + noise1d(W, 70, 16)
    mountain(mid, 0.15, 260, 0.15, texture=0.4, cun=40, dots=50)
    near = np.minimum(peak(1080, 170, 960, 400, 1.5), peak(1400, 350, 980, 240, 1.7)) + noise1d(W, 60, 30) \
        + noise1d(W, 22, 9)
    mountain(near, 0.34, 330, 0.32, texture=0.55, cun=55, dots=90, lean=0.2)
    mn = cv.fbm(scales=(48, 96, 192, 384))
    cv.lighten(np.exp(-((cv.yy - 820) / 140) ** 2) * (0.45 + 0.5 * mn) + 0.9 * smoothstep(900, 1100, cv.yy))

cv.save(out)
print("ok")
