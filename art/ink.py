"""Procedural ink-wash toolkit.

Everything works in "density" space: 0 is bare paper, 1 is solid ink.
Layers combine like transparent washes (transmittance multiplies), and the
final image is grayscale ink on pure white so a page can blend it with
mix-blend-mode: multiply and dissolve its edges with a CSS mask.
"""
from contextlib import contextmanager
import numpy as np
import cv2


class Canvas:
    def __init__(self, w, h, seed=0):
        self.w, self.h = w, h
        self.rng = np.random.default_rng(seed)
        self.T = np.ones((h, w), np.float32)  # transmittance; density = 1 - T
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.xx, self.yy = xx, yy
        self.layers = {}

    @contextmanager
    def into(self, name):
        """Paint into a named layer instead of the main sheet (layers multiply back together)."""
        main = self.T
        self.T = self.layers.setdefault(name, np.ones_like(main))
        try:
            yield
        finally:
            self.layers[name] = self.T
            self.T = main

    def lighten_all(self, amount):
        self.lighten(amount)
        for k in list(self.layers):
            with self.into(k):
                self.lighten(amount)

    def save_T(self, T, path, floor=0.012):
        D = 1 - T
        D = np.where(D < floor, 0, D)
        img = (255 * (1 - np.clip(D, 0, 1))).round().astype(np.uint8)
        cv2.imwrite(path, img)
        return img

    # ---------- noise ----------
    def fbm(self, scales=(6, 12, 24, 48, 96, 192), lowbias=1.0, shape=None):
        h, w = shape or (self.h, self.w)
        out = np.zeros((h, w), np.float32)
        tot = 0.0
        for s in scales:
            gh, gw = max(2, h // s + 3), max(2, w // s + 3)
            n = self.rng.random((gh, gw)).astype(np.float32)
            up = cv2.resize(n, (w + 2 * s, h + 2 * s), interpolation=cv2.INTER_CUBIC)[s:s + h, s:s + w]
            wt = s ** lowbias
            out += up * wt
            tot += wt
        out /= tot
        lo, hi = np.percentile(out, 1), np.percentile(out, 99)
        return np.clip((out - lo) / (hi - lo + 1e-6), 0, 1)

    # ---------- compositing ----------
    def add(self, density, alpha=1.0):
        d = np.clip(density * alpha, 0, 1)
        self.T *= (1 - d)

    def lighten(self, amount):
        """Mist: pull ink back toward paper. amount 0..1 per pixel."""
        D = 1 - self.T
        D *= (1 - np.clip(amount, 0, 1))
        self.T = 1 - D

    def density(self):
        return 1 - self.T

    def save(self, path, floor=0.012, gamma=1.0):
        D = self.density()
        D = np.where(D < floor, 0, D)
        D = np.clip(D, 0, 1) ** gamma
        img = (255 * (1 - D)).round().astype(np.uint8)
        cv2.imwrite(path, img)
        return img

    # ---------- washes ----------
    def wash(self, sdf, pigment=0.15, soft=6.0, wobble=10.0, edge=0.25, edge_w=10.0,
             gran=0.35, var=0.5, bloom=0.0):
        """sdf > 0 inside the shape. Returns a density layer (not yet added)."""
        n_edge = self.fbm(scales=(8, 16, 32, 64))
        field = sdf + wobble * (n_edge - 0.5) * 2
        mask = 1 / (1 + np.exp(np.clip(-field / soft, -60, 60)))
        inner = 1 / (1 + np.exp(np.clip(-(field - edge_w * 1.2) / (edge_w * 0.7), -60, 60)))
        pig = self.fbm(scales=(48, 96, 192, 384, 512))
        grain = self.fbm(scales=(2, 4, 8), lowbias=0.5)
        d = mask * pigment * ((1 - var) + var * 1.4 * pig)
        d *= (1 + gran * (grain - 0.5) * 2)
        ragged = self.fbm(scales=(6, 12, 24))
        d += mask * (1 - inner) * edge * (0.3 + 1.1 * ragged)  # pigment pools at the drying edge
        if bloom:
            blm = self.fbm(scales=(16, 32, 64))
            d *= (1 - bloom * np.clip((blm - 0.55) * 4, 0, 1) * inner)
        return np.clip(d, 0, 1)

    def sdf_circle(self, cx, cy, r):
        return r - np.hypot(self.xx - cx, self.yy - cy)

    def sdf_ring(self, cx, cy, r, half):
        return half - np.abs(np.hypot(self.xx - cx, self.yy - cy) - r)

    # ---------- brush ----------
    def stroke(self, pts, width, load=0.9, decay=0.35, dry=0.5, bristles=18,
               taper=(0.12, 0.25), press=None, bleed=0.18, bleed_sigma=2.2,
               jitter=0.25, alpha=1.0, fade=None):
        """Bristle brush along a polyline.

        width: base width in px. load: starting ink. decay: ink lost over the
        stroke. dry: how much bristles break up as ink runs out.
        fade: optional per-pixel multiplier map applied to the result.
        """
        pts = np.asarray(pts, np.float32)
        if len(pts) < 2:
            return
        seg = np.diff(pts, axis=0)
        seglen = np.hypot(seg[:, 0], seg[:, 1])
        L = float(seglen.sum())
        if L < 1:
            return
        n = max(8, int(L / 1.6))
        s = np.concatenate([[0], np.cumsum(seglen)])
        t = np.linspace(0, L, n)
        x = np.interp(t, s, pts[:, 0])
        y = np.interp(t, s, pts[:, 1])
        dx, dy = np.gradient(x), np.gradient(y)
        nl = np.hypot(dx, dy) + 1e-6
        nx, ny = -dy / nl, dx / nl
        u = t / L
        a, b = taper
        tp = np.minimum(np.clip(u / max(a, 1e-3), 0, 1), np.clip((1 - u) / max(b, 1e-3), 0, 1))
        tp = np.sqrt(tp)
        if press is None:
            k = self.rng.random(4)
            press = 0.62 + 0.38 * (0.5 + 0.5 * np.sin(2 * np.pi * (u * (0.5 + k[0]) + k[1]))) * (0.6 + 0.4 * np.cos(np.pi * u * (1 + 2 * k[2])))
        wv = width * tp * press
        pad = int(width * 1.5 + 12)
        x0, x1 = int(max(0, x.min() - pad)), int(min(self.w, x.max() + pad))
        y0, y1 = int(max(0, y.min() - pad)), int(min(self.h, y.max() + pad))
        if x1 <= x0 or y1 <= y0:
            return
        layer = np.zeros((y1 - y0, x1 - x0), np.float32)
        nb = max(3, int(bristles))
        offs = np.linspace(-1, 1, nb) + self.rng.normal(0, 0.04, nb)
        thick = max(1, int(round(width / nb * 1.5)))
        for j in range(nb):
            lj = load * (1 + self.rng.normal(0, 0.06))
            rate = decay * (1 + self.rng.normal(0, 0.5) * dry)
            edge_pen = abs(offs[j]) ** 2 * dry * 0.35
            ink = lj - rate * u - edge_pen * u * 2
            ink += self.rng.normal(0, 0.05, n).cumsum() * 0.05 * dry
            ink -= dry * 0.5 * np.clip(u - 0.45 - self.rng.random() * 0.4, 0, None) * self.rng.random()
            brk = cv2.GaussianBlur(self.rng.normal(0, 1, (1, n)).astype(np.float32), (0, 0), sigmaX=4 + 8 * self.rng.random())[0]
            brk = (brk - brk.min()) / (brk.max() - brk.min() + 1e-6)
            ink -= dry * 1.3 * smoothstep(0.2, 1.0, u) * (1 - brk) ** 1.5
            jit = self.rng.normal(0, jitter, n).cumsum() * 0.03
            px = x + nx * (offs[j] * wv / 2 + jit) - x0
            py = y + ny * (offs[j] * wv / 2 + jit) - y0
            step = 2
            for i in range(0, n - step, step):
                c = float(ink[i])
                if c <= 0.22 or wv[i] < 0.6:
                    continue
                cv2.line(layer, (int(px[i] * 4), int(py[i] * 4)), (int(px[i + step] * 4), int(py[i + step] * 4)),
                         min(1.0, 0.5 + 0.6 * c), thick, cv2.LINE_AA, 2)
        layer = cv2.GaussianBlur(layer, (0, 0), 0.6)
        if bleed:
            halo = cv2.GaussianBlur(layer, (0, 0), bleed_sigma)
            feather = self.fbm(scales=(4, 8, 16), shape=layer.shape)
            wet = np.clip(layer.max() * 1.0, 0, 1)
            layer = np.maximum(layer, halo * bleed * (0.4 + 1.2 * feather) * wet)
        if fade is not None:
            layer *= fade[y0:y1, x0:x1]
        sub = self.T[y0:y1, x0:x1]
        sub *= (1 - np.clip(layer * alpha, 0, 1))

    def circle_pts(self, cx, cy, r, sweep=None, start=None, wobble=0.012):
        start = self.rng.uniform(0, 2 * np.pi) if start is None else start
        sweep = (2 * np.pi * self.rng.uniform(0.93, 1.06)) if sweep is None else sweep
        n = max(24, int(abs(sweep) * r / 2))
        th = start + np.linspace(0, sweep, n)
        k = self.rng.random(3) * 2 * np.pi
        rr = r * (1 + wobble * (np.sin(2 * th + k[0]) + 0.6 * np.sin(3 * th + k[1]) + 0.3 * np.sin(5 * th + k[2])))
        return np.stack([cx + rr * np.cos(th), cy + rr * np.sin(th)], 1)

    def line_pts(self, x0, y0, x1, y1, bow=0.0, wobble=0.6):
        n = max(8, int(np.hypot(x1 - x0, y1 - y0) / 6))
        u = np.linspace(0, 1, n)
        px = x0 + (x1 - x0) * u
        py = y0 + (y1 - y0) * u
        L = np.hypot(x1 - x0, y1 - y0) + 1e-6
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        off = bow * L * 4 * u * (1 - u) + wobble * np.sin(u * np.pi * self.rng.uniform(1, 3) + self.rng.uniform(0, 6))
        return np.stack([px + nx * off, py + ny * off], 1)

    def dot(self, cx, cy, r, ink=0.85, wet=0.5):
        sdf = r - np.hypot(self.xx - cx, self.yy - cy)
        y0, y1 = int(max(0, cy - r * 4)), int(min(self.h, cy + r * 4))
        x0, x1 = int(max(0, cx - r * 4)), int(min(self.w, cx + r * 4))
        s = sdf[y0:y1, x0:x1]
        nz = self.rng.random(s.shape).astype(np.float32)
        nz = cv2.GaussianBlur(nz, (0, 0), max(1, r / 3))
        nz = (nz - nz.mean()) / (nz.std() + 1e-6)
        m = 1 / (1 + np.exp(-(s + nz * r * 0.25) / 1.2))
        halo = cv2.GaussianBlur(m, (0, 0), r * 0.5) * wet * 0.35
        d = np.clip(np.maximum(m * ink, halo), 0, 1)
        self.T[y0:y1, x0:x1] *= (1 - d)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def blob_sdf(cv, cx, cy, rx, ry, wob=0.35, seed_scale=(64, 128, 256)):
    """Irregular soft blob for wet-on-wet clouds."""
    n = cv.fbm(scales=seed_scale)
    d = np.hypot((cv.xx - cx) / rx, (cv.yy - cy) / ry)
    return (1 - d + wob * (n - 0.5) * 2) * min(rx, ry)
