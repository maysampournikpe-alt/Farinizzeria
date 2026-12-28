"""Draws every piece of food on the site from maths: no photos, no AI images.
Each item is a height map plus colour, lit by one lamp, then saved as WebP.
Run: pip install numpy scipy pillow && python3 tools/bake.py
"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, zoom, distance_transform_edt as edt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'art')
rng = np.random.default_rng(48)
C = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float) / 255
mix = lambda a, b, t: a + (b - a) * t
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def noise(h, w, cell, octaves=3):
    """Smooth value noise, roughly -1..1, with features `cell` px wide."""
    out, amp = np.zeros((h, w)), 1.0
    for _ in range(octaves):
        gh, gw = int(h / cell) + 4, int(w / cell) + 4
        g = zoom(rng.uniform(-1, 1, (gh, gw)), max(cell, 1), order=3)[int(cell):int(cell) + h, int(cell):int(cell) + w]
        out += amp * g
        amp *= .5
        cell = max(cell / 2, 1)
    return out / 1.5


class Scene:
    def __init__(s, h, w):
        s.H, s.rgb = np.zeros((h, w)), np.zeros((h, w, 3))
        s.a, s.spec = np.zeros((h, w)), np.zeros((h, w))
        s.h, s.w = h, w
        s.y, s.x = np.mgrid[0:h, 0:w].astype(float)

    def put(s, mask, height, rgb, spec=0., over=True):
        """Lay material on top of what is there. mask 0..1, height in px."""
        m = mask[..., None]
        base = blur(s.H, 5) if over else 0
        s.H = mix(s.H, base + height, np.clip(mask * 1.0, 0, 1))
        s.rgb = mix(s.rgb, rgb, m)
        s.spec = mix(s.spec, spec, mask)
        s.a = np.maximum(s.a, mask)

    def stamp(s, patch, cx, cy, rot=0., scale=1.):
        from scipy.ndimage import affine_transform
        ph, prgb, pa, psp = patch
        n = ph.shape[0]
        R = int(n * .75 * scale) + 2
        x0, x1, y0, y1 = max(int(cx) - R, 0), min(int(cx) + R, s.w), max(int(cy) - R, 0), min(int(cy) + R, s.h)
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        dx, dy = (xx - cx) / scale, (yy - cy) / scale
        c, k = np.cos(rot), np.sin(rot)
        u, v = c * dx + k * dy + n / 2, -k * dx + c * dy + n / 2
        from scipy.ndimage import map_coordinates as mc
        S = lambda q: mc(q, [v, u], order=1, mode='constant')
        a = S(pa); sl = (slice(y0, y1), slice(x0, x1))
        base = blur(s.H[sl], 9)
        s.H[sl] = mix(s.H[sl], base + S(ph) * scale, a)
        s.rgb[sl] = mix(s.rgb[sl], np.dstack([S(prgb[..., i]) for i in range(3)]) / np.maximum(1, 1), a[..., None])
        s.spec[sl] = mix(s.spec[sl], S(psp), a)
        s.a[sl] = np.maximum(s.a[sl], a)

    def render(s, shadow=True, amb=.60, gain=.66):
        H = blur(s.H, .8)
        gy, gx = np.gradient(H)
        k = .50
        nz = 1 / np.sqrt(1 + (gx * k) ** 2 + (gy * k) ** 2)
        nx, ny = -gx * k * nz, -gy * k * nz
        L = np.array([-.48, -.62, .62]); L /= np.linalg.norm(L)
        dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        Hv = L + [0, 0, 1]; Hv /= np.linalg.norm(Hv)
        sp = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1)
        sh = np.zeros_like(H)
        if shadow:
            for i in range(2, 34, 2):
                q = np.roll(np.roll(H, int(i * .62), 0), int(i * .48), 1)
                sh = np.maximum(sh, np.clip((q - H - i * .62) / 9, 0, 1))
        sh = blur(sh, 2.2)
        ao = np.exp(-np.clip(blur(H, 9) - H, 0, None) * .055)
        light = (amb + gain * dif * (1 - .62 * sh)) * ao
        warm = np.array([1.06, 1.0, .92])
        rgb = s.rgb * light[..., None] * mix(np.array([.98, .94, 1.02]), warm, np.clip(dif, 0, 1)[..., None])
        hl = s.spec * (sp ** 46 * .75 + sp ** 9 * .10) * (1 - .8 * sh)
        rgb = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - np.clip(hl, 0, 1))[..., None]
        grey = rgb.mean(2, keepdims=True); rgb = grey + (rgb - grey) * 1.16
        return np.dstack([np.clip(rgb, 0, 1), np.clip(s.a, 0, 1)])


def save(img, name, size=None, q=86):
    im = Image.fromarray((img * 255).round().astype('uint8'), 'RGBA')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.webp'), quality=q, alpha_quality=90, method=6)
    print(name, im.size, os.path.getsize(os.path.join(OUT, name + '.webp')) // 1024, 'KB')


# ---- shapes: signed distance in px, positive inside ---------------------------------
def disc(s, r, wob=.014):
    dx, dy = s.x - s.w / 2, s.y - s.h / 2
    t = np.arctan2(dy, dx); w = sum(np.sin(t * k + rng.uniform(0, 6.3)) / k ** .8 for k in (2, 3, 5, 7, 11))
    return r * (1 + wob * w) - np.hypot(dx, dy)

def slab(s, hw, hh, r=46, wob=7):
    qx, qy = np.abs(s.x - s.w / 2) - hw + r, np.abs(s.y - s.h / 2) - hh + r
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return -d + wob * noise(s.h, s.w, 70, 2)


# ---- bread --------------------------------------------------------------------------
def bread(s, d, rim=62, lift=30, raw=False, char=1.0):
    n1, n2, n3 = noise(s.h, s.w, 90), noise(s.h, s.w, 34), noise(s.h, s.w, 5, 2)
    rw = rim * (1 + .22 * n1)
    t = np.clip(d / rw, 0, 1)
    prof = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * (d < rw)
    prof = np.maximum(prof, ss(0, .35, t) * .32)
    bub = np.clip(n2 - .15, 0, 1) * prof
    H = lift * prof * (1 + .2 * n1) + bub * 15 + n3 * .9
    if raw:
        col = mix(C('ecd9b2'), C('fbf0d6'), ss(-.5, .7, n2)[..., None])
    else:
        heat = np.clip(prof * .75 + bub * .5 + n1 * .25, 0, 1.3)
        col = mix(C('f0c987'), C('d58b3b'), ss(.2, .75, heat)[..., None])
        col = mix(col, C('a9571f'), ss(.62, 1.15, heat + n3 * .12)[..., None])
        spots = ss(.36, .62, noise(s.h, s.w, 26, 3) + .25 * bub) * ss(.35, .8, prof)
        col = mix(col, C('3a1a10'), (spots * .82 * char)[..., None])
        col = mix(col, C('f7e3bb'), (ss(.45, .8, noise(s.h, s.w, 60, 2)) * .35 * prof)[..., None])
    s.put(ss(0, 2.2, d), H, col, .06, over=False)
    s.d = d - rw * .80
    return s

def sauce(s, thick=5, edge=16, col=('c22a14', '8f1408')):
    n, f = noise(s.h, s.w, 48), noise(s.h, s.w, 9, 2)
    m = ss(0, 7, s.d + edge * n)
    c = mix(C(col[0]), C(col[1]), ss(-.5, .7, n + .5 * f)[..., None])
    s.put(m, thick + 3.2 * n + 3.4 * f, c, .55, over=False if s.H.max() == 0 else True)

def cheese(s, cover=.0, thick=8, brown=.8, edge=2):
    n, f, b = noise(s.h, s.w, 74), noise(s.h, s.w, 18, 1), noise(s.h, s.w, 30, 2)
    v = n + .28 * f + cover
    m = ss(-.10, .10, v) * ss(edge, edge + 14, s.d + 13 * f)
    c = mix(C('ffd67a'), C('fff4cf'), ss(-.05, .6, v)[..., None])
    c = mix(c, C('e08a35'), (ss(.25, .75, b) * .55 * brown)[..., None])
    c = mix(c, C('9c4a1a'), (ss(.62, .95, b + .25 * f) * .75 * brown)[..., None])
    s.put(m * .97, thick * ss(-.1, .3, v) + 1.5 * f + 5 * np.clip(b, 0, 1), c, .6)


# ---- toppings: small square patches ---------------------------------------------------
def patch(n, fn):
    s = Scene(n, n); fn(s); return s.H, s.rgb, s.a, s.spec

def pepperoni(r=50):
    def f(s):
        d = disc(s, r, .02); n, g = noise(s.h, s.w, 14), noise(s.h, s.w, 4, 2); t = np.clip(1 - d / r, 0, 1)
        c = mix(C('c8321c'), C('a51f12'), ss(-.4, .6, n)[..., None])
        c = mix(c, C('ee9a6a'), (ss(.45, .7, g) * .6)[..., None])
        c = mix(c, C('4d0f08'), (ss(.76, 1.0, t + .07 * n) * .85)[..., None])
        s.put(ss(0, 2, d), 5 + 13 * t ** 3.2 + g * 1.0, c, .8, over=False)
    return patch(int(r * 2.5), f)

def basil(L=74):
    def f(s):
        c0 = s.w / 2; u = (s.x - c0) / L; bend = .10 * np.sin(u * 2.4)
        v = (s.y - c0) / L - bend
        hw = .36 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (1 - .32 * u) * (np.abs(u) < 1)
        d = (hw - np.abs(v)) * L
        vein = np.exp(-(v * L / 2.2) ** 2)
        side = np.exp(-(((np.abs(v) * 1.1 - u) * 5.2 % 1 - .5) * L / 5.2 / 3.0) ** 2) * .55
        c = mix(C('2f7a34'), C('17501f'), ss(-.5, .6, noise(s.h, s.w, 18))[..., None])
        c = mix(c, C('8cbf5c'), np.clip(vein * .7 + side * .45, 0, 1)[..., None])
        h = 9 + 10 * (1 - np.clip(np.abs(v) / np.maximum(hw, .01), 0, 1)) ** .6 - 5 * vein - 1.6 * side + 7 * u ** 2
        s.put(ss(0, 1.8, d), h, c, .38, over=False)
    return patch(int(L * 2.3), f)

def ricotta(r=44):
    def f(s):
        d = disc(s, r, .07); n, g = noise(s.h, s.w, 13), noise(s.h, s.w, 5, 2)
        t = np.clip(d / r, 0, 1)
        c = mix(C('fff9ec'), C('f3dfba'), ss(0, .8, n)[..., None])
        s.put(ss(0, 3, d), 26 * np.sqrt(1 - (1 - t) ** 2) + 5 * n * t + 2.6 * g, c, .32, over=False)
    return patch(int(r * 2.7), f)

def lump(r, c1, c2, c3, h=22, wob=.12, spec=.4, sq=1.):
    def f(s):
        s.y = (s.y - s.h / 2) * sq + s.h / 2
        d = disc(s, r, wob); n, g = noise(s.h, s.w, 12), noise(s.h, s.w, 4, 2); t = np.clip(d / r, 0, 1)
        c = mix(C(c1), C(c2), ss(-.4, .6, n)[..., None]); c = mix(c, C(c3), (ss(.35, .8, g + .3 * n) * .7)[..., None])
        s.put(ss(0, 2.5, d), h * np.sqrt(1 - (1 - t) ** 2) + 4 * n + 2.4 * g, c, spec, over=False)
    return patch(int(r * 3), f)

def ring(r, w, c1, c2, h=8, squash=1.):
    def f(s):
        q = np.hypot(s.x - s.w / 2, (s.y - s.h / 2) * squash); d = w - np.abs(q - r + 3 * noise(s.h, s.w, 30))
        s.put(ss(0, 1.8, d), h * np.sqrt(np.clip(d / w, 0, 1)), mix(C(c1), C(c2), ss(-.8 * w, w, q - r)[..., None]), .5, over=False)
    return patch(int(r * 3), f)

def drizzle(s, pts, w=5.5, col=('d8610f', 'f7a531')):
    im = np.ones((s.h, s.w), bool); P = np.array(pts)
    for i in range(len(P) - 1):
        k = int(np.hypot(*(P[i + 1] - P[i])) * 2) + 2
        for q in np.linspace(P[i], P[i + 1], k):
            a, b = int(q[1]), int(q[0])
            if 0 <= a < s.h and 0 <= b < s.w: im[a, b] = False
    d = w * (1 + .45 * noise(s.h, s.w, 40)) - edt(im)
    t = np.clip(d / w, 0, 1)
    s.put(ss(0, 1.8, d) * .94, 8 * np.sqrt(1 - (1 - t) ** 2), mix(C(col[0]), C(col[1]), t[..., None]), 1.0, over=s.H.max() > 0)

def pour(w, h, seed=3, m=.17):
    """A loose, hand-poured ribbon that stays on the pizza."""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 900)
    p, q = r.uniform(0, 6.3, 3), r.uniform(0, 6.3, 3)
    x = .62 * np.sin(2 * np.pi * 3.1 * t + p[0]) + .30 * np.sin(2 * np.pi * 7.3 * t + p[1]) + .1 * np.sin(2 * np.pi * 13 * t + p[2])
    y = (2 * t - 1) * .78 + .24 * np.cos(2 * np.pi * 6.2 * t + q[0]) + .08 * np.sin(2 * np.pi * 11 * t + q[1])
    k = np.minimum(1, .98 / np.maximum(np.hypot(x, y), .01))
    return np.stack([w / 2 + x * k * w * (.5 - m), h / 2 + y * k * h * (.5 - m)], 1)

def scatter(n, inside, sep, seed):
    r = np.random.default_rng(seed); pts = []
    for _ in range(6000):
        p = r.uniform(0, 1, 2)
        if inside(*p) and all(np.hypot(*(p - q)) > sep for q in pts): pts.append(p)
        if len(pts) == n: break
    return pts

PEP = [pepperoni(r) for r in (52, 49, 54)]
BAS = [basil(l) for l in (76, 66, 84)]
RIC = [ricotta(r) for r in (42, 48)]
CHX = [lump(r, 'f3d3a0', 'd99a55', '8f4a1d', 24, .16, .3, q) for r, q in ((38, 1.5), (34, 1.2), (42, 1.7))]
SAU = [lump(r, '8a3f22', '6b2a17', '3b130c', 24, .1, .6) for r in (30, 26)]
ONI = [ring(r, 6, 'fbeef2', 'a32c68', 9, 1.1) for r in (40, 30, 48)]
PCH = [ring(r, 7, 'e9e38a', 'a8b335', 10) for r in (20, 24)]
CIL = [lump(r, '3f8f3b', '2a6b2b', '78b552', 8, .3, .2) for r in (11, 14)]
COT = [lump(r, 'fffaf0', 'f6e8cc', 'ffffff', 10, .25, .1) for r in (7, 9)]

HAM = [lump(r, 'f4aaa4', 'e2837f', 'fbd5cc', 9, .12, .35, q) for r, q in ((28, 1.4), (24, 1.1))]
MUS = [lump(r, 'f1e2c8', 'd3b48a', '94704a', 10, .2, .25, 1.5) for r in (30, 25)]
OLI = [ring(r, 7, '3a2b35', '17101a', 9) for r in (15, 13)]
BEL = [ring(r, 5, 'e23b1f', 'b31c10', 9, 1.7) for r in (38, 30)]
MZR = [lump(r, 'fffdf2', 'fdf0cc', 'f7d08a', 7, .1, .55) for r in (72, 60)]

def top(s, kinds, inside, seed, scale=1.):
    r = np.random.default_rng(seed)
    for bank, n, sep in kinds:
        for u, v in scatter(n, inside, sep, int(r.integers(1e6))):
            s.stamp(bank[int(r.integers(len(bank)))], u * s.w, v * s.h, r.uniform(0, 6.28), scale * r.uniform(1.02, 1.2))

in_disc = lambda R: (lambda u, v: np.hypot(u - .5, v - .5) < R)
in_box = lambda a, b: (lambda u, v: abs(u - .5) < a and abs(v - .5) < b)
SETS = {
    'cheese': [(BAS, 3, .3)],
    'pepperoni': [(PEP, 22, .145)],
    'dolce': [(PEP, 13, .17), (RIC, 8, .2), (BAS, 6, .24)],
    'rocoto': [(CHX, 15, .13), (ONI, 9, .18), (PCH, 10, .15), (COT, 60, .03), (CIL, 26, .06)],
    'meat': [(PEP, 11, .18), (SAU, 18, .1), (HAM, 20, .1)],
    'margherita': [(MZR, 8, .2), (BAS, 8, .2)],
    'veggie': [(MUS, 14, .13), (BEL, 9, .17), (ONI, 8, .18), (OLI, 20, .1), (COT, 50, .03)],
}

def pizza(name, kind, shape, N=1000):
    if shape == 'ny':
        s = Scene(N, N); bread(s, disc(s, N * .475)); inside = in_disc(.35)
    else:
        s = Scene(int(N * .72), N); bread(s, slab(s, N * .47, N * .325), rim=50, lift=40); inside = in_box(.375, .32)
    if kind == 'rocoto': sauce(s, col=('e08a2a', 'b3541a'))
    else: sauce(s)
    cheese(s, .42 if kind in ('cheese', 'pepperoni') else -.12 if kind == 'margherita' else .2)
    top(s, SETS[kind], inside, len(name) * 7 + 3)
    if kind == 'dolce': drizzle(s, pour(s.w, s.h, 3), 6.5)
    if kind == 'rocoto': drizzle(s, pour(s.w, s.h, 8), 6.5, ('f3e3bd', 'fffaf0'))
    save(s.render(), name, (int(s.w * .72), int(s.h * .72)), 82)


# ---- hero layers ----------------------------------------------------------------------
def hero():
    global rng
    N = 1100
    for raw in (True, False):
        rng = np.random.default_rng(7)
        s = Scene(N, N); bread(s, disc(s, N * .475), raw=raw); save(s.render(), 'dough-raw' if raw else 'dough-baked', (1000, 1000), 82)
    d = s.d
    s = Scene(N, N); s.d = d; sauce(s, 7); save(s.render(shadow=False), 'sauce', (1000, 1000), 80)
    s = Scene(N, N); s.d = d; cheese(s, .14, 11); save(s.render(shadow=False), 'cheese', (1000, 1000), 82)
    s = Scene(N, N); drizzle(s, pour(N, N, 3), 7); save(s.render(shadow=False), 'honey', (1000, 1000), 84)
    MOZ = [lump(r, 'fffdf4', 'fbf0d8', 'fffaf0', 26, .09, .45) for r in (34, 40, 30)]
    cell, bank = 200, PEP + BAS + RIC + MOZ
    atlas = np.zeros((cell, cell * len(bank), 4))
    for i, p in enumerate(bank):
        s = Scene(cell, cell); s.stamp(p, cell / 2, cell / 2, 0, 1.08); atlas[:, i * cell:(i + 1) * cell] = s.render(shadow=False)
    save(atlas, 'toppings', None, 86)


# ---- side views -----------------------------------------------------------------------
def band(s, x0, x1, y0, y1, r, wob, cell, c1, c2, puff, z, spec=.1, c3=None):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    qx, qy = np.abs(s.x - cx) - hw + r, np.abs(s.y - cy) - hh + r
    d = r - (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0)) + wob * noise(s.h, s.w, cell, 2)
    n, g = noise(s.h, s.w, 40), noise(s.h, s.w, 6, 2); t = np.clip(d / min(hh, 60), 0, 1)
    c = mix(C(c1), C(c2), ss(-.5, .6, n + .3 * g)[..., None])
    if c3: c = mix(c, C(c3), (ss(.25, .7, 1 - t + .4 * n) * .75)[..., None])
    s.put(ss(0, 2.2, d), z + puff * np.sqrt(1 - (1 - t) ** 2) + 2.2 * g, c, spec, over=False)

def crumb(s, x0, x1, y0, y1, z):
    r = np.random.default_rng(5)
    for _ in range(95):
        cx, cy, a, b = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(5, 19), r.uniform(4, 11)
        q = 1 - np.hypot((s.x - cx) / a, (s.y - cy) / b); m = ss(0, .3, q)
        s.H -= 4.5 * m; s.rgb = mix(s.rgb, C('e0b16c'), (.5 * m)[..., None])

def sandwich(name, fill):
    s = Scene(640, 940)
    band(s, 95, 845, 395, 535, 34, 6, 60, 'f8e2b6', 'f1cf94', 26, 20, .05, 'c0702c'); crumb(s, 125, 815, 425, 505, 20)
    for y0, y1, x0, x1, wob, cell, c1, c2, puff, z, sp, c3 in fill:
        band(s, x0, x1, y0, y1, (y1 - y0) / 2.05, wob, cell, c1, c2, puff, z, sp, c3)
    band(s, 85, 855, 105, 262, 62, 7, 80, 'f8e2b6', 'f1cf94', 30, 24, .08, 'b8652a'); crumb(s, 130, 810, 165, 235, 24)
    top_ = ss(168, 130, s.y + 9 * noise(s.h, s.w, 60)) * s.a * (s.y < 200)
    s.rgb = mix(s.rgb, mix(C('d98e3e'), C('a4551f'), ss(-.4, .6, noise(s.h, s.w, 34))[..., None]), (top_ * .92)[..., None])
    s.spec = np.maximum(s.spec, top_ * .5)
    save(s.render(), name, (705, 480), 82)

def desserts():
    # tiramisu, side on
    s = Scene(640, 800)
    lay = [(440, 520, 'c08a52', '94602f', '5a3216'), (370, 450, 'fff3d6', 'f6e0b4', None), (292, 380, 'c08a52', '94602f', '5a3216'), (205, 305, 'fff6e0', 'f8e6c0', None)]
    for y0, y1, a, b, c in lay: band(s, 130, 670, y0, y1, 22, 6, 50, a, b, 18, 20, .12, c)
    band(s, 126, 674, 172, 236, 24, 7, 30, '5b321c', '3a1c0f', 20, 30, .02); s.H += (s.y < 236) * noise(s.h, s.w, 4, 1) * 3 * s.a
    save(s.render(), 'tiramisu', (600, 480), 82)
    # limoncello cheesecake, from above
    s = Scene(640, 800); X, Y = s.x - 110, s.y - 320
    ang = np.arctan2(Y, X); R = np.hypot(X, Y)
    d = np.minimum((.42 - np.abs(ang)) * R * .95, 590 - R) + 3 * noise(s.h, s.w, 50)
    n = noise(s.h, s.w, 60); g = noise(s.h, s.w, 5, 2)
    s.put(ss(0, 2.4, d), 46 * np.sqrt(np.clip(d / 26, 0, 1)) + n * 2 + g * .6, mix(C('fff2c2'), C('fbe08e'), ss(-.5, .7, n)[..., None]), .4, over=False)
    m = ss(530, 538, R + 4 * g) * s.a; s.rgb = mix(s.rgb, mix(C('c98a45'), C('955722'), ss(-.6, .6, g)[..., None]), m[..., None]); s.H += m * (10 + 5 * g); s.spec *= 1 - m
    def lemon(q):
        r = np.hypot(q.x - q.w / 2, q.y - q.h / 2); a = np.arctan2(q.y - q.h / 2, q.x - q.w / 2); d = 62 - r
        seg = np.abs(np.sin(a * 4)); pulp = ss(.18, .34, seg) * ss(52, 46, r) * ss(4, 9, r)
        q.put(ss(0, 2, d), 9 + 3 * pulp, mix(mix(C('f5c518'), C('fff7d0'), ss(0, 7, d)[..., None]), C('fbd63c'), pulp[..., None]), .7, over=False)
    P = patch(150, lemon); s.stamp(P, 540, 285, .4); s.stamp(P, 470, 360, 1.2, .9); s.stamp(BAS[0], 585, 380, .7, .8)
    save(s.render(), 'cheesecake', (600, 480), 82)
    # gelato
    for name, c1, c2, c3 in (('gelato-chocolate', '7a4428', '542a17', '3b1b0e'), ('gelato-vanilla', 'fff2cf', 'f3dba2', 'e5c27a')):
        s = Scene(640, 800)
        for cx, cy, r in ((310, 260, 138), (492, 268, 132), (400, 190, 140)):
            q = np.hypot(s.x - cx, s.y - cy) / r; n, g = noise(s.h, s.w, 46), noise(s.h, s.w, 8, 2)
            rip = np.sin((s.y - cy + .35 * (s.x - cx)) / 11 + 2.5 * n)
            s.put(ss(0, 2.4, (1 - q) * r + 7 * n), 74 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) + 4 * rip + 5 * n + 2.6 * g + cy * .12,
                  mix(mix(C(c1), C(c2), ss(-.6, .7, n)[..., None]), C(c3), (ss(.3, 1, -rip) * .35)[..., None]), .4, over=False)
        t = (s.y - 300) / 250; hw = 252 - 74 * np.clip(t, 0, 1)
        d = np.minimum(np.minimum(hw - np.abs(s.x - 400), (s.y - 300) - .00028 * -(s.x - 400) ** 2 - 0), 552 - s.y - .0006 * (s.x - 400) ** 2)
        u = np.clip((s.x - 400) / hw, -1, 1); stripe = ss(-.12, .12, np.sin(np.arcsin(u) * 11))
        col = mix(C('fff3dc'), C('b91d47'), stripe[..., None])
        s.put(ss(0, 2, d), 95 + 120 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), col, .18, over=False)
        save(s.render(), name, (600, 480), 82)


def main():
    global rng
    jobs = {
        'hero': hero, 'desserts': desserts,
        'ny-pepperoni': lambda: pizza('ny-pepperoni', 'pepperoni', 'ny'), 'ny-dolce': lambda: pizza('ny-dolce', 'dolce', 'ny'),
        'ny-rocoto': lambda: pizza('ny-rocoto', 'rocoto', 'ny'), 'ny-meat': lambda: pizza('ny-meat', 'meat', 'ny'),
        'roman-cheese': lambda: pizza('roman-cheese', 'cheese', 'roman'), 'roman-dolce': lambda: pizza('roman-dolce', 'dolce', 'roman'),
        'roman-rocoto': lambda: pizza('roman-rocoto', 'rocoto', 'roman'),
        'roman-margherita': lambda: pizza('roman-margherita', 'margherita', 'roman'), 'roman-veggie': lambda: pizza('roman-veggie', 'veggie', 'roman'),
        'roman-pepperoni': lambda: pizza('roman-pepperoni', 'pepperoni', 'roman'),
        'pesto': lambda: sandwich('pesto', [
            (356, 414, 84, 856, 9, 40, 'd93a22', 'b02314', 18, 22, .6, None), (292, 372, 80, 850, 11, 60, 'fffdf4', 'f7ecd4', 26, 23, .4, None),
            (262, 308, 74, 864, 13, 26, '6d9a2f', '476f1c', 14, 25, .5, 'a9c95a'), (244, 276, 70, 868, 13, 22, '3b8a3d', '1f5e29', 12, 26, .3, '8cbf5c')]),
        'prosciutto': lambda: sandwich('prosciutto', [
            (345, 415, 80, 860, 12, 34, 'c9566a', 'a83248', 22, 22, .5, 'f7d9cf'), (318, 368, 95, 835, 9, 40, 'd93a22', 'b02314', 18, 24, .6, None),
            (268, 332, 78, 850, 11, 60, 'fffdf4', 'f7ecd4', 24, 22, .4, None), (244, 284, 70, 868, 14, 26, '3b8a3d', '1f5e29', 14, 26, .3, '8cbf5c')]),
        'mortadella': lambda: sandwich('mortadella', [
            (350, 418, 74, 866, 16, 36, 'f2a9a4', 'e58c8b', 22, 24, .5, 'fbe0d8'), (300, 366, 84, 850, 15, 30, 'f4b4ae', 'e79592', 22, 22, .5, 'fde8e0'),
            (262, 322, 80, 856, 13, 60, 'fffdf4', 'f7ecd4', 26, 25, .45, None), (246, 276, 74, 862, 11, 18, 'a9bf5a', '7d9a35', 12, 26, .4, 'd8e29a')]),
        'porchetta': lambda: sandwich('porchetta', [
            (322, 418, 84, 852, 13, 44, 'e2b08c', 'c4855c', 28, 22, .45, '8a4a26'), (282, 346, 86, 850, 12, 60, 'fffdf4', 'f7ecd4', 24, 23, .4, None), (258, 300, 92, 842, 10, 30, 'b5301b', '7f1c10', 14, 25, .6, None),
            (242, 276, 74, 866, 11, 24, '3b8a3d', '1f5e29', 12, 26, .3, '8cbf5c')]),
    }
    for k in sys.argv[1:] or jobs:
        rng = np.random.default_rng(48 + len(k)); jobs[k]()

if __name__ == '__main__': main()
