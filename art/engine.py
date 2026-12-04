"""Landing piece: Babbage's Analytical Engine plan (1840), rendered as ink wash.

The central wheel becomes one ensō-like stroke; the mill sits in wet ink on the
left; the store runs off to the right and dissolves into mist.

Usage: engine.py seed out.png [--layers] [--name TEXT --font FILE --size PX]
  --layers  also writes out-base.png (everything but the big circle) and out-enso.png
            (the big circle alone), so a page can draw the circle on load.
  --nospiral  leaves out the spiral and centre dot inside the wheel (room for a name set over it).
  --name    reserves TEXT as bare paper inside the central wheel's wash (other ink stops
            short of the letters). Implies --layers.
"""
import sys
import numpy as np
import cv2
from ink import Canvas, smoothstep, blob_sdf

args = sys.argv[1:]
def opt(flag, default=None):
    return args[args.index(flag) + 1] if flag in args else default
NAME = opt("--name")
LAYERS = "--layers" in args or NAME is not None
W, H = 2400, 1500
seed = int(args[0]) if args else 7
cv = Canvas(W, H, seed=seed)
rng = cv.rng
CX, CY, R = 1060, 740, 318
_stroke, _dot = cv.stroke, cv.dot
if LAYERS:
    def _front_stroke(*a, **k):
        with cv.into("front"):
            _stroke(*a, **k)
    def _front_dot(*a, **k):
        with cv.into("front"):
            _dot(*a, **k)
    cv.stroke, cv.dot = _front_stroke, _front_dot
    cv.layers["front"] = np.ones_like(cv.T)
    cv.layers["enso"] = np.ones_like(cv.T)

keep = None
if NAME:
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(opt("--font"), int(opt("--size", 270)))
    x0, y0, x1, y1 = font.getbbox(NAME)
    tw, th = x1 - x0, y1 - y0
    tx, ty = int(CX + 12 - tw / 2 - x0), int(CY + 10 - th / 2 - y0)
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).text((tx, ty), NAME, font=font, fill=255)
    L = (np.asarray(im) > 127).astype(np.uint8)
    outside = cv2.distanceTransform(1 - L, cv2.DIST_L2, 5) - cv2.distanceTransform(L, cv2.DIST_L2, 5)
    field = outside.astype(np.float32) - 2            # >0 outside the reserved letters
    keep = smoothstep(-1, 2, field).astype(np.float32)  # other ink stops at the letters

fade = ((1 - 0.9 * smoothstep(1700, 2380, cv.xx)) * (1 - 0.5 * smoothstep(1120, 1400, cv.yy))).astype(np.float32)

# ---- atmosphere: wet clouds laid down first
cv.add(cv.wash(blob_sdf(cv, 820, 760, 760, 470, wob=0.45), pigment=0.045, soft=40, wobble=0, edge=0.05,
               edge_w=40, gran=0.1, var=0.8, bloom=0.6))
cv.add(cv.wash(blob_sdf(cv, 560, 760, 330, 420, wob=0.4, seed_scale=(32, 64, 128)), pigment=0.07, soft=18,
               wobble=0, edge=0.09, edge_w=24, gran=0.15, var=0.8, bloom=0.7))

# distant ridge behind the store, the engine's horizon
xs_ = np.arange(W, dtype=np.float32)
ridge = 1020 - 210 * np.exp(-((xs_ - 1930) / 300) ** 2) - 120 * np.exp(-((xs_ - 2270) / 170) ** 2) \
        - 18 * np.sin(xs_ / 41) * np.exp(-((xs_ - 2000) / 420) ** 2)
sdf_r = cv.yy - ridge[None, :]
m = cv.wash(sdf_r, pigment=0.13, soft=3, wobble=10, edge=0.16, edge_w=10, gran=0.25, var=0.7)
m *= np.exp(-np.clip(sdf_r, 0, None) / 160) * smoothstep(1450, 1750, cv.xx)
cv.add(m)

# ---- central wheels: an inner wash, offset from the line, then one heavy stroke
if NAME:  # the wheel's wash carries the name, left as bare paper
    cv.add(cv.wash(np.minimum(blob_sdf(cv, CX + 18, CY + 14, R * 0.95, R * 0.92, wob=0.08, seed_scale=(32, 64)), field),
                   pigment=0.27, soft=2.5, wobble=2.5, edge=0.26, edge_w=8, gran=0.08, var=0.6, bloom=0.45))
else:
    cv.add(cv.wash(blob_sdf(cv, CX + 18, CY + 14, R * 0.93, R * 0.9, wob=0.08, seed_scale=(32, 64)),
                   pigment=0.085, soft=5, wobble=0, edge=0.22, edge_w=14, gran=0.08, var=0.65, bloom=0.5))
with cv.into("enso") if LAYERS else cv.into("_main_enso"):
    _stroke(cv.circle_pts(CX, CY, R, start=np.deg2rad(150), sweep=2 * np.pi * 0.94, wobble=0.007),
            width=50, load=1.05, decay=0.62, dry=1.4, bristles=30, taper=(0.025, 0.12), bleed=0.25)
cv.stroke(cv.circle_pts(CX + 4, CY - 3, R - 40, start=np.deg2rad(-20), sweep=2 * np.pi * 0.55, wobble=0.01),
          width=5, load=0.5, decay=0.5, dry=1.2, bristles=6, taper=(0.1, 0.4), alpha=0.55)
if not NAME and "--nospiral" not in args:
    th = np.linspace(0, 2 * np.pi * 2.25, 900)
    rr = 34 + (R - 92) * th / th.max()
    cv.stroke(np.stack([CX + rr * np.cos(th + 0.6), CY + rr * np.sin(th + 0.6)], 1), width=6, load=0.36,
              decay=0.32, dry=1.5, bristles=6, taper=(0.04, 0.5), bleed=0.12, alpha=0.5)
    cv.dot(CX + 2, CY, 14, ink=0.95)

# ---- table axes around the wheel
t_angles = [-122, -100, -77, -54, 27, 57, 80, 103, 126]
washed = set(rng.choice(len(t_angles), 4, replace=False).tolist())
for k, ang in enumerate(t_angles):
    a = np.deg2rad(ang + rng.normal(0, 2))
    d = R + 152 + rng.normal(0, 10)
    sx, sy = CX + d * np.cos(a), CY + d * np.sin(a)
    rs = 54 + rng.normal(0, 5)
    if k in washed:
        cv.add(cv.wash(cv.sdf_circle(sx + rng.normal(0, 7), sy + rng.normal(0, 7), rs * rng.uniform(0.8, 1.1)),
                       pigment=rng.uniform(0.1, 0.22), soft=3, wobble=6, edge=0.25, edge_w=6, gran=0.2, var=0.6,
                       bloom=0.4))
    cv.stroke(cv.circle_pts(sx, sy, rs, wobble=0.02, sweep=2 * np.pi * rng.uniform(0.82, 1.04)),
              width=rng.uniform(9, 15), load=1.0, decay=0.65, dry=1.2, bristles=12, taper=(0.05, 0.22))
    r0, r1 = R + 30, d - rs - 8
    cv.stroke(cv.line_pts(CX + r0 * np.cos(a), CY + r0 * np.sin(a), CX + r1 * np.cos(a), CY + r1 * np.sin(a),
                          bow=rng.normal(0, 0.015)),
              width=6, load=0.85, decay=0.5, dry=1.0, bristles=5, taper=(0.15, 0.25))
    for _ in range(rng.integers(2, 6)):
        aa = a + rng.normal(0, 0.15)
        dd = d + rs + rng.uniform(20, 110)
        bx, by = CX + dd * np.cos(aa), CY + dd * np.sin(aa)
        br = rng.uniform(12, 30)
        if rng.random() < 0.22:
            cv.dot(bx, by, rng.uniform(4, 8), ink=0.9)
            continue
        cv.stroke(cv.circle_pts(bx, by, br, wobble=0.03, sweep=2 * np.pi * rng.uniform(0.6, 1.0)),
                  width=rng.uniform(3, 5), load=rng.uniform(0.4, 0.75), decay=0.5, dry=1.2, bristles=4,
                  taper=(0.1, 0.3), fade=fade)

# ---- the mill: two A axes in wet, heavy ink
for (ax, ay, ar) in [(585, 485, 124), (572, 1000, 134)]:
    cv.add(cv.wash(blob_sdf(cv, ax - 10, ay + 12, ar * 1.02, ar * 0.98, wob=0.12, seed_scale=(16, 32, 64)),
                   pigment=0.40, soft=4, wobble=0, edge=0.32, edge_w=9, gran=0.08, var=0.45, bloom=0.35))
    cv.stroke(cv.circle_pts(ax, ay, ar, wobble=0.012, sweep=2 * np.pi * rng.uniform(0.9, 1.02)),
              width=rng.uniform(26, 34), load=1.05, decay=0.55, dry=1.2, bristles=24, taper=(0.04, 0.16))
    vx, vy = CX - ax, CY - ay
    L = np.hypot(vx, vy)
    ux, uy = vx / L, vy / L
    cv.stroke(cv.line_pts(ax + ux * (ar + 12), ay + uy * (ar + 12), CX - ux * (R + 30), CY - uy * (R + 30),
                          bow=0.04), width=12, load=0.95, decay=0.55, dry=1.0, bristles=9, taper=(0.08, 0.2))
    for _ in range(3):
        aa = rng.uniform(0, 2 * np.pi)
        pr = rng.uniform(15, 28)
        px, py = ax + (ar + pr + 10) * np.cos(aa), ay + (ar + pr + 10) * np.sin(aa)
        cv.stroke(cv.circle_pts(px, py, pr, sweep=2 * np.pi * rng.uniform(0.6, 1)), width=4, load=0.6,
                  decay=0.5, dry=1.3, bristles=4)
cv.stroke(cv.line_pts(585, 485 + 140, 574, 1000 - 148, bow=0.015), width=9, load=0.9, decay=0.55, dry=1.0,
          bristles=8, taper=(0.1, 0.1))

# ---- anticipating carriages, and loose wheels already half lost at the left
for (fx, fy, fr), (tx, ty) in [((290, 640, 60), (585, 485)), ((300, 1150, 64), (572, 1000))]:
    cv.stroke(cv.circle_pts(fx, fy, fr, sweep=2 * np.pi * 0.9), width=11, load=0.9, decay=0.65, dry=1.3,
              bristles=10)
    vx, vy = tx - fx, ty - fy
    L = np.hypot(vx, vy)
    cv.stroke(cv.line_pts(fx + vx / L * (fr + 8), fy + vy / L * (fr + 8), tx - vx / L * 148, ty - vy / L * 148),
              width=6, load=0.8, decay=0.5, dry=1.1, bristles=5)
for (lx, ly, lr) in [(140, 800, 34), (110, 925, 20), (175, 1000, 44)]:
    cv.stroke(cv.circle_pts(lx, ly, lr, sweep=2 * np.pi * 0.75), width=4, load=0.45, decay=0.55, dry=1.5, bristles=5)

# ---- the store, dissolving rightward into the ridge and mist
cv.stroke(cv.line_pts(1400, 822, 2390, 814, bow=0.002, wobble=1.5), width=11, load=1.0, decay=0.95, dry=1.6,
          bristles=10, taper=(0.02, 0.04), fade=fade)
xs = np.arange(1500, 2400, 118)
for i, sx in enumerate(xs):
    for row, sy in enumerate((895, 1000)):
        r_ = 43 + rng.normal(0, 2)
        if rng.random() < 0.35:
            cv.add(cv.wash(cv.sdf_circle(sx + rng.normal(0, 6), sy + rng.normal(0, 6), r_ * 0.9),
                           pigment=0.12 + 0.06 * row, soft=3, wobble=5, edge=0.22, edge_w=5, gran=0.2) * fade)
        cv.stroke(cv.circle_pts(sx + rng.normal(0, 2), sy + rng.normal(0, 2), r_, wobble=0.02,
                                sweep=2 * np.pi * rng.uniform(0.75, 1.03)),
                  width=rng.uniform(6, 10), load=0.95, decay=0.65, dry=1.3, bristles=7, fade=fade)
    cv.stroke(cv.line_pts(sx, 828, sx, 895 - 45), width=4, load=0.75, decay=0.4, dry=1.0, bristles=4, fade=fade)
    cv.stroke(cv.line_pts(sx, 895 + 45, sx, 1000 - 45), width=3.5, load=0.7, decay=0.4, dry=1.0, bristles=3,
              fade=fade)
for (ix, iy, ir, pig) in [(1440, 632, 50, 0.22), (1392, 975, 46, 0.36)]:
    cv.add(cv.wash(cv.sdf_circle(ix - 6, iy + 6, ir), pigment=pig, soft=3, wobble=5, edge=0.25, edge_w=6,
                   gran=0.25, bloom=0.4))
    cv.stroke(cv.circle_pts(ix, iy, ir), width=14, load=1.0, decay=0.6, dry=1.1, bristles=12)
    vx, vy = CX - ix, CY - iy
    L = np.hypot(vx, vy)
    cv.stroke(cv.line_pts(ix + vx / L * (ir + 10), iy + vy / L * (ir + 10), CX - vx / L * (R + 30),
                          CY - vy / L * (R + 30)), width=7, load=0.9, decay=0.5, dry=1.0, bristles=6)

# ---- mist
mn = cv.fbm(scales=(48, 96, 192, 384))
band = np.exp(-((cv.yy - 1230) / 140) ** 2)
cv.lighten_all(band * (0.3 + 0.55 * mn) + 0.55 * smoothstep(2000, 2400, cv.xx) * (0.55 + 0.45 * mn)
               + 0.6 * smoothstep(1300, 1500, cv.yy))

out = args[1] if len(args) > 1 and not args[1].startswith("--") else "out/engine.png"
if NAME:
    for k in ("front",):
        cv.layers[k] = 1 - (1 - cv.layers[k]) * keep
    cv.T = 1 - (1 - cv.T) * keep
if LAYERS:
    base = cv.T * cv.layers["front"]
    cv.save_T(base, out.replace(".png", "-base.png"))
    cv.save_T(cv.layers["enso"], out.replace(".png", "-enso.png"))
    cv.save_T(base * cv.layers["enso"], out)
else:
    cv.T = cv.T * cv.layers.get("_main_enso", 1)
    cv.save(out)
print("ok")
