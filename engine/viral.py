import sys, os, json, math, subprocess
VID = sys.argv[1]
ROOT = os.environ.get("MC_PROJ", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proyectos"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = [sys.argv[0], "info"]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from make3 import F, clamp, eo, back, BLACK, XB
sys.argv = _argv
os.chdir(os.path.join(ROOT, VID))

W, H, FPS, K = 1080, 1920, 30, 2
def P(v): return v * K
def I(v): return int(round(v * K))
def layer(): return Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
YEL = (255, 222, 60); WHITE = (255, 255, 255); INK = (20, 20, 30); RED = (255, 70, 80); GREEN = (70, 220, 130)
CYAN = (80, 220, 255); ORANGE = (255, 150, 50); SKIN = (240, 196, 160)

S = json.load(open("script.json")); D = json.load(open("durs.json"))
GAP = 0.22
L = []; t = 0.05
for d in D:
    L.append((t, t + d)); t += d + GAP
TOTAL = round(L[-1][1] + 0.12, 2)
def st(i): return L[i][0]
def en(i): return L[i][1]
SCENES = [(i, 0.0 if i == 0 else round(st(i) - GAP / 2, 3), TOTAL if i == len(L) - 1 else round(st(i + 1) - GAP / 2, 3)) for i in range(len(L))]

THEME = {"tierra": ((6, 10, 40), (40, 20, 90), "¿QUÉ PASARÍA SI…?"),
         "datos": ((30, 6, 40), (110, 20, 90), "¿SABÍAS QUE…?"),
         "agujero": ((30, 8, 6), (110, 40, 10), "SUPONGAMOS QUE…"),
         "estratosfera": ((2, 4, 16), (20, 40, 100), "SUPONGAMOS QUE…"),
         "luna": ((4, 8, 30), (30, 50, 110), "¿QUÉ PASARÍA SI…?"),
         "cuerpo": ((40, 6, 20), (140, 20, 60), "¿SABÍAS QUE…?"),
         "luz": ((4, 4, 20), (20, 30, 80), "SUPONGAMOS QUE…"),
         "elevador": ((16, 10, 24), (70, 50, 100), "SUPONGAMOS QUE…"),
         "arenas": ((30, 20, 8), (130, 100, 50), "SUPONGAMOS QUE…"),
         "everest": ((6, 14, 34), (60, 100, 160), "SUPONGAMOS QUE…"),
         "rayo": ((6, 6, 20), (40, 40, 90), "SUPONGAMOS QUE…"),
         "avion": ((6, 16, 36), (30, 80, 140), "SUPONGAMOS QUE…"),
         "jupiter": ((16, 8, 4), (90, 50, 20), "SUPONGAMOS QUE…"),
         "cavar": ((30, 14, 6), (110, 60, 20), "SUPONGAMOS QUE…"),
         "marianas": ((2, 10, 30), (10, 60, 120), "SUPONGAMOS QUE…"),
         "sintraje": ((4, 4, 16), (30, 20, 80), "SUPONGAMOS QUE…"),
         "sol": ((20, 8, 4), (120, 50, 10), "¿QUÉ PASARÍA SI…?"),
         "humanos": ((8, 20, 14), (40, 90, 60), "¿QUÉ PASARÍA SI…?"),
         "negro": ((4, 2, 10), (40, 16, 60), "¿QUÉ PASARÍA SI…?"),
         "animales": ((6, 30, 20), (20, 120, 80), "¿SABÍAS QUE…?"),
         "historia": ((34, 20, 6), (130, 80, 20), "¿SABÍAS QUE…?"),
         "espacio": ((6, 4, 26), (60, 20, 120), "¿SABÍAS QUE…?"),
         "voyager": ((2, 4, 16), (24, 28, 80), "ÚLTIMA HORA"),
         "gta": ((30, 6, 40), (190, 50, 120), "ÚLTIMA HORA"),
         "hera": ((6, 6, 14), (50, 34, 70), "ÚLTIMA HORA")}.get(VID, ((4, 6, 20), (30, 40, 100), os.environ.get("MC_LABEL", "SUPONGAMOS QUE…")))

# ---------------- background ----------------
def make_bg():
    y = np.linspace(0, 1, H * K)[:, None]; x = np.linspace(-1, 1, W * K)[None, :]
    c0, c1 = np.array(THEME[0], float), np.array(THEME[1], float)
    g = np.exp(-((x * 0.8) ** 2 + ((y - 0.42) * 1.6) ** 2))[..., None]
    arr = c0 * (1 - g) + c1 * g
    vig = np.clip(1.15 - 0.55 * (x ** 2 + ((y - 0.5) * 1.3) ** 2), 0.35, 1)[..., None]
    arr = arr * vig
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
BG = make_bg()
rng = np.random.RandomState(11)
PARTS = [(rng.rand() * W, rng.rand() * H, 1.5 + 4 * rng.rand(), 10 + 40 * rng.rand(), rng.rand() * 6.28) for _ in range(70)]
def particles(d, t):
    for x, y, r, sp, ph in PARTS:
        yy = (y - sp * t) % H; xx = x + 14 * math.sin(t * 0.5 + ph)
        a = int(60 + 60 * math.sin(t * 1.5 + ph))
        d.ellipse([P(xx - r * 2.5), P(yy - r * 2.5), P(xx + r * 2.5), P(yy + r * 2.5)], fill=(255, 255, 255, a // 5))
        d.ellipse([P(xx - r), P(yy - r), P(xx + r), P(yy + r)], fill=(255, 255, 255, a))

# ---------------- generic drawing ----------------
def glow(d, x, y, r, col, a=110, n=7):
    if PRO and getattr(d, "_image", None) is not None and d._image.mode == "RGBA" and not getattr(d, "_tmp", False):
        R = r * (1 + n * 0.18) + 2; x0, y0 = int(P(x - R)), int(P(y - R)); sz = int(P(2 * R)) + 2
        lay = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay, "RGBA"); dd._tmp = True
        glow(dd, x - x0 / K, y - y0 / K, r, col, a, n)
        d._image.alpha_composite(lay, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0))) if x0 > -sz and y0 > -sz else None
        return
    for k in range(n, 0, -1):
        rr = r * (1 + k * 0.18)
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=col + (int(a / n * (n - k + 1) / 2),))

def text(d, xy, s, size, col=WHITE, a=255, anchor="mm", stroke=6, font=BLACK):
    d.text((P(xy[0]), P(xy[1])), s, font=F(font, size), fill=col + (int(a),), anchor=anchor, stroke_width=I(stroke), stroke_fill=(0, 0, 0, int(a * 0.85)))

def pill(img, x, y, s, size, t, t0, face=YEL, fg=INK, rot=0):
    a = back((t - t0) / 0.35)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay)
    f = F(BLACK, size); tw = d.textlength(s, font=f) / K
    d.rounded_rectangle([P(x - tw / 2 - 30), P(y - size * 0.78 + 10), P(x + tw / 2 + 30), P(y + size * 0.78 + 10)], P(size), fill=(0, 0, 0, 120))
    d.rounded_rectangle([P(x - tw / 2 - 30), P(y - size * 0.78), P(x + tw / 2 + 30), P(y + size * 0.78)], P(size), fill=face + (255,))
    d.text((P(x), P(y)), s, font=f, fill=fg + (255,), anchor="mm")
    place(img, lay, x, y, a, rot)

def stamp(img, s, x, y, t, t0, size=90, face=RED, rot=-6):
    a = clamp((t - t0) / 0.22)
    if a <= 0: return
    lay = layer(); d = ImageDraw.Draw(lay)
    f = F(BLACK, size); tw = d.textlength(s, font=f) / K
    d.rounded_rectangle([P(x - tw / 2 - 40), P(y - size * 0.75 + 14), P(x + tw / 2 + 40), P(y + size * 0.75 + 14)], P(30), fill=(0, 0, 0, 130))
    d.rounded_rectangle([P(x - tw / 2 - 40), P(y - size * 0.75), P(x + tw / 2 + 40), P(y + size * 0.75)], P(30), fill=face + (255,), outline=(255, 255, 255, 255), width=I(6))
    d.text((P(x), P(y)), s, font=f, fill=(255, 255, 255, 255), anchor="mm")
    place(img, lay, x, y, 2.0 - eo(a), rot, min(1, a * 3))

def _inv(cx, cy, s, rot):
    cx, cy = P(cx), P(cy); a = math.radians(rot)
    c, si = math.cos(a) / s, math.sin(a) / s
    return (c, si, cx - c * cx - si * cy, -si, c, cy + si * cx - c * cy)
def place(img, lay, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s <= 0.01 or alpha <= 0.01: return
    if s != 1 or rot: lay = lay.transform(lay.size, Image.AFFINE, _inv(cx, cy, s, rot), resample=Image.BILINEAR)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay)

def counter(d, fmt, x, y, t, t0, dur, size, col=YEL, v1=1.0):
    if t < t0: return
    q = eo((t - t0) / dur)
    text(d, (x, y), fmt(q * v1), size, col)

def heart(d, x, y, s, col):
    d.ellipse([P(x - 52 * s), P(y - 40 * s), P(x + 4 * s), P(y + 14 * s)], fill=col + (255,))
    d.ellipse([P(x - 4 * s), P(y - 40 * s), P(x + 52 * s), P(y + 14 * s)], fill=col + (255,))
    d.polygon([(P(x - 50 * s), P(y - 4 * s)), (P(x + 50 * s), P(y - 4 * s)), (P(x), P(y + 60 * s))], fill=col + (255,))

def share_plane(img, t, t0, x=540, y=1060):
    a = clamp((t - t0) / 0.4)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    q = (t - t0)
    px, py = x - 160 + 320 * eo(min(1, q / 1.2)), y + 40 - 80 * eo(min(1, q / 1.2))
    glow(d, px, py, 70, CYAN, 90)
    pts = [(px + 90, py), (px - 70, py - 60), (px - 30, py), (px - 70, py + 60)]
    d.polygon([(P(a_), P(b_)) for a_, b_ in pts], fill=(255, 255, 255, 255))
    d.polygon([(P(px - 30), P(py)), (P(px + 90), P(py)), (P(px - 50), P(py + 40))], fill=(200, 230, 255, 255))
    for k in range(4):
        d.line([P(px - 90 - k * 40), P(py + 10 + k * 8), P(px - 120 - k * 40), P(py + 14 + k * 8)], fill=(255, 255, 255, 120), width=I(5))
    pill(img, x, y + 150, "MÁNDASELO A ALGUIEN", 46, t, t0 + 0.2, face=CYAN)

# ---------------- spheres ----------------
def make_tex(kind, w=512, h=256, seed=3):
    if PRO and kind == "earth": w, h = 1536, 768
    r = np.random.RandomState(seed)
    n = np.zeros((h, w))
    for sc, amp in (((8, 1.0), (16, 0.5), (32, 0.25), (64, 0.12), (128, 0.07), (256, 0.04)) if (PRO and kind == "earth") else ((8, 1.0), (16, 0.5), (32, 0.25), (64, 0.12))):
        small = r.rand(max(2, h * sc // w), sc)
        im = Image.fromarray((small * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        n += amp * np.asarray(im, float) / 255
    n /= 1.87
    if PRO and kind == "earth":
        wx = np.sin(np.pi * np.arange(w) / w)[None, :] ** 2
        n = n * wx + np.roll(n, w // 2, axis=1) * (1 - wx)
        n = (n - n.mean()) * 1.35 + 0.5
    lat = np.linspace(90, -90, h)[:, None] + 0 * n
    if kind == "earth":
        land = n > 0.53
        ocean = np.stack([20 + 30 * n, 70 + 60 * n, 170 + 60 * n], -1)
        green = np.stack([50 + 60 * n, 130 + 60 * n, 60 + 30 * n], -1)
        desert = np.stack([190 + 30 * n, 160 + 30 * n, 100 + 20 * n], -1)
        lc = np.where((np.abs(lat) < 30)[..., None] & (n > 0.62)[..., None], desert, green)
        col = np.where(land[..., None], lc, ocean)
        if PRO:
            hf = (n - 0.53) * 4
            gray = col.mean(-1, keepdims=True)
            col = np.where(land[..., None], (col * 0.7 + gray * 0.3) * (0.7 + 0.4 * np.clip(hf, 0, 1))[..., None], col * (0.85 + 0.3 * n)[..., None])
            coast = np.clip(1 - np.abs(n - 0.53) * 40, 0, 1)[..., None]
            col = col * (1 - coast * 0.5) + np.array([90, 190, 220.0]) * coast * 0.5
        ice = (np.abs(lat) > (86 if PRO else 68) + 6 * n)
        col = np.where(ice[..., None], np.array([235, 240, 250.0]), col)
        if PRO:
            r2 = np.random.RandomState(seed + 9); c = np.zeros((h, w))
            for sc, amp in ((6, 1.0), (12, 0.6), (24, 0.35), (48, 0.2), (96, 0.1)):
                sm = r2.rand(max(2, h * sc // w), sc)
                c += amp * np.asarray(Image.fromarray((sm * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
            c /= 2.25
            c = c * wx + np.roll(c, w // 2, axis=1) * (1 - wx); c = (c - c.mean()) * 1.3 + 0.47
            band = 0.6 + 0.4 * np.cos(np.radians(lat) * 3) ** 2
            ca = np.clip((c * band - 0.42) * 3.2, 0, 0.9)[..., None]
            col = col * (1 - ca) + np.array([245, 248, 255.0]) * ca
    elif kind == "venus":
        b = np.sin(np.radians(lat) * 9 + n * 5)
        col = np.stack([220 + 30 * b, 160 + 30 * b + 20 * n, 80 + 20 * b], -1)
    elif kind == "jupiter":
        b = np.sin(np.radians(lat) * 7 + n * 2.5)
        col = np.stack([200 + 40 * b, 150 + 40 * b, 100 + 30 * b], -1)
        spot = ((lat + 22) ** 2 / 40 + (np.linspace(0, 360, w)[None, :] - 120) ** 2 / 300) < 1
        col = np.where(spot[..., None], np.array([190, 80, 50.0]), col)
    elif kind == "moon":
        cr = (n > 0.6).astype(float) * 0.25 + (n < 0.38).astype(float) * 0.15
        g = 140 + 90 * n - 60 * cr
        col = np.stack([g, g, g + 6], -1)
    else:
        col = np.stack([255 + 0 * n, 200 + 40 * n, 60 + 60 * n], -1)
    return np.clip(col, 0, 255)
TEX = {}
PRO = True
_GRID = {}
def sphere(R, rot, kind="earth", light=(-0.55, -0.35, 0.76), night_lights=False, atmo=(90, 170, 255)):
    if kind not in TEX: TEX[kind] = make_tex(kind)
    tex = TEX[kind]; th, tw = tex.shape[:2]
    Rp = int(R * K)
    if Rp not in _GRID:
        ys, xs = np.mgrid[-Rp:Rp, -Rp:Rp].astype(float) + 0.5
        x, y = xs / Rp, ys / Rp; rr = x * x + y * y; m = rr < 1
        z = np.sqrt(np.clip(1 - rr, 0, 1))
        tilt = math.radians(18); yt = y * math.cos(tilt) - z * math.sin(tilt); zt = y * math.sin(tilt) + z * math.cos(tilt)
        lat = np.arcsin(np.clip(-yt, -1, 1)); lon = np.arctan2(x, zt)
        _GRID[Rp] = (x, y, z, m, lat, lon, rr)
    x, y, z, m, lat, lon, rr = _GRID[Rp]
    u = ((lon + rot) / (2 * math.pi) * tw).astype(int) % tw
    v = np.clip(((math.pi / 2 - lat) / math.pi * th).astype(int), 0, th - 1)
    col = tex[v, u]
    lx, ly, lz = light; ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    dot = (x * lx + y * ly + z * lz) / ln
    shade = np.clip(dot, 0, 1) ** 0.8 * 0.95 + 0.06
    out = col * shade[..., None]
    if night_lights:
        dark = np.clip(-dot * 3, 0, 1)
        out += (np.array([255, 200, 120.0]) * (np.sin(u * 0.9) * np.sin(v * 1.3) > 0.7)[..., None] * dark[..., None] * 0.5)
    spec = np.clip(dot, 0, 1) ** 30 * 60
    out += spec[..., None]
    rim = np.clip((rr - 0.75) / 0.25, 0, 1) ** 2 * np.clip(dot + 0.4, 0, 1)
    out = out * (1 - rim[..., None] * 0.5) + np.array(atmo, float) * rim[..., None] * 0.7
    a = np.where(m, 255, 0)
    edge = np.clip((1 - np.sqrt(rr)) * Rp / 1.5, 0, 1)
    rgba = np.dstack([np.clip(out, 0, 255), a * edge]).astype("uint8")
    return Image.fromarray(rgba, "RGBA")

_HALO = {}
def halo(R, atmo):
    key = (int(R), atmo)
    if key not in _HALO:
        pad = int(R * 0.35); sz = int(P(R * 2 + pad * 2))
        h = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); dd = ImageDraw.Draw(h)
        c = sz / 2
        dd.ellipse([c - P(R * 1.03), c - P(R * 1.03), c + P(R * 1.03), c + P(R * 1.03)], fill=atmo + (230,))
        h = h.filter(ImageFilter.GaussianBlur(P(R * 0.07)))
        h2 = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d2 = ImageDraw.Draw(h2)
        d2.ellipse([c - P(R * 1.1), c - P(R * 1.1), c + P(R * 1.1), c + P(R * 1.1)], fill=atmo + (90,))
        h2 = h2.filter(ImageFilter.GaussianBlur(P(R * 0.18)))
        h2.alpha_composite(h); _HALO[key] = h2
    return _HALO[key]
def put_sphere(img, cx, cy, R, rot, kind="earth", light=(-0.55, -0.35, 0.76), atmo=(90, 170, 255), **kw):
    d = ImageDraw.Draw(img, "RGBA")
    if PRO:
        hl = halo(R, atmo); img.alpha_composite(hl, (int(P(cx) - hl.width / 2), int(P(cy) - hl.height / 2)))
    else: glow(d, cx, cy, R * 0.98, atmo, 70, 8)
    sp = sphere(R, rot, kind, light, atmo=atmo, **kw)
    img.alpha_composite(sp, (int(P(cx) - sp.width / 2), int(P(cy) - sp.height / 2)))

# ---------------- figures & icons ----------------
def figure(img, x, y, s, rot=0, col=(255, 90, 90), arms=0.0, legs=0.0, wave=False, t=0):
    lay = Image.new("RGBA", (I(300 * s), I(400 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = 150 * s, 200 * s
    def Q(a, b): return (P(cx + a * s), P(cy + b * s))
    lw = I(22 * s)
    d.line([Q(-18, 40), Q(-30 - 30 * legs, 140)], fill=(40, 50, 90, 255), width=lw)
    d.line([Q(18, 40), Q(30 + 30 * legs, 140)], fill=(40, 50, 90, 255), width=lw)
    d.rounded_rectangle([Q(-45, -70), Q(45, 50)], P(30 * s), fill=col + (255,))
    la = -60 - 80 * arms; ra = -120 + 80 * arms
    if wave: ra = -60 + 30 * math.sin(t * 12)
    for sx, an in ((-1, la), (1, ra)):
        sxp = 40 * sx
        ex = sxp + math.cos(math.radians(an if sx > 0 else 180 - an)) * 90 * (1 if sx > 0 else 1)
        ey = -50 + math.sin(math.radians(an)) * 90
        d.line([Q(sxp, -50), Q(ex, ey)], fill=col + (255,), width=lw)
        d.ellipse([Q(ex - 14, ey - 14), Q(ex + 14, ey + 14)], fill=SKIN + (255,))
    d.ellipse([Q(-45, -160), Q(45, -70)], fill=SKIN + (255,))
    d.chord([Q(-48, -166), Q(48, -96)], 180, 360, fill=(60, 40, 30, 255))
    d.ellipse([Q(-22, -124), Q(-8, -108)], fill=INK + (255,)); d.ellipse([Q(8, -124), Q(22, -108)], fill=INK + (255,))
    d.ellipse([Q(-12, -96), Q(12, -82)], fill=(150, 50, 50, 255))
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))

def house(d, x, y, s, col=(230, 120, 90)):
    d.rectangle([P(x - 60 * s), P(y - 60 * s), P(x + 60 * s), P(y + 40 * s)], fill=(240, 230, 210, 255))
    d.polygon([(P(x - 75 * s), P(y - 55 * s)), (P(x + 75 * s), P(y - 55 * s)), (P(x), P(y - 120 * s))], fill=col + (255,))
    d.rectangle([P(x - 15 * s), P(y - 5 * s), P(x + 15 * s), P(y + 40 * s)], fill=(120, 80, 50, 255))
def car(d, x, y, s, col=(60, 160, 255)):
    d.rounded_rectangle([P(x - 90 * s), P(y - 30 * s), P(x + 90 * s), P(y + 20 * s)], P(16 * s), fill=col + (255,))
    d.rounded_rectangle([P(x - 50 * s), P(y - 70 * s), P(x + 40 * s), P(y - 20 * s)], P(16 * s), fill=col + (255,))
    d.rectangle([P(x - 40 * s), P(y - 60 * s), P(x + 30 * s), P(y - 30 * s)], fill=(200, 230, 255, 255))
    for wx in (-55, 55): d.ellipse([P(x + (wx - 22) * s), P(y), P(x + (wx + 22) * s), P(y + 44 * s)], fill=(30, 30, 30, 255))
def tree(d, x, y, s, bend=0.0):
    d.line([P(x), P(y), P(x + bend * 60 * s), P(y - 120 * s)], fill=(110, 70, 40, 255), width=I(18 * s))
    d.ellipse([P(x + bend * 90 * s - 70 * s), P(y - 220 * s), P(x + bend * 90 * s + 70 * s), P(y - 90 * s)], fill=(60, 170, 80, 255))
def speedlines(d, t, n=16, col=(255, 255, 255), vertical=False, dirx=1, a=150):
    r = np.random.RandomState(7)
    for k in range(n):
        if vertical:
            x = 80 + r.rand() * 920; y = (r.rand() * 2400 - t * 2600 * (0.6 + r.rand())) % 2200 - 140
            d.line([P(x), P(y), P(x), P(y + 120 + 160 * r.rand())], fill=col + (a,), width=I(4 + 4 * r.rand()))
        else:
            y = 300 + r.rand() * 1000; x = (r.rand() * 1600 + dirx * t * 2400 * (0.6 + r.rand())) % 1500 - 200
            d.line([P(x), P(y), P(x - dirx * (120 + 160 * r.rand())), P(y)], fill=col + (a,), width=I(4 + 4 * r.rand()))
def gauge(img, x, y, r, q, label, t):
    d = ImageDraw.Draw(img, "RGBA")
    d.arc([P(x - r), P(y - r), P(x + r), P(y + r)], 180, 360, fill=(255, 255, 255, 60), width=I(26))
    d.arc([P(x - r), P(y - r), P(x + r), P(y + r)], 180, 180 + 180 * q, fill=(255, int(220 - 160 * q), 60, 255), width=I(26))
    an = math.radians(180 + 180 * q + 2 * math.sin(t * 40) * q)
    d.line([P(x), P(y), P(x + math.cos(an) * r * 0.85), P(y + math.sin(an) * r * 0.85)], fill=WHITE + (255,), width=I(10))
    d.ellipse([P(x - 16), P(y - 16), P(x + 16), P(y + 16)], fill=WHITE + (255,))
    text(d, (x, y + 60), label, 40, WHITE)
def sun(d, x, y, r, t):
    glow(d, x, y, r, (255, 200, 60), 160, 9)
    for k in range(12):
        an = k / 12 * 6.283 + t * 0.4
        d.line([P(x + math.cos(an) * r * 1.2), P(y + math.sin(an) * r * 1.2), P(x + math.cos(an) * r * 1.55), P(y + math.sin(an) * r * 1.55)], fill=(255, 220, 90, 255), width=I(10))
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 220, 90, 255))
def moon(d, x, y, r, bg):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(235, 235, 250, 255))
    d.ellipse([P(x - r * 0.4), P(y - r * 1.1), P(x + r * 1.4), P(y + r * 0.7)], fill=bg + (255,))

# =============== TIERRA ===============
def T_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        stop = en(0) - 0.7
        rot = t * 3.2 if t < stop else stop * 3.2 + 0.25 * (1 - math.exp(-(t - stop) * 8))
        put_sphere(img, 540, 820, 330, rot)
        if t < stop: speedlines(d, t, 10, CYAN, a=90)
        text(d, (540, 360), "¿QUÉ PASARÍA SI…", 82, YEL, stroke=8)
        if t > stop: stamp(img, "¡STOP!", 540, 820, t, stop, size=130, rot=-8)
    elif i == 1:
        put_sphere(img, 540, 700, 270, t * 1.2)
        for k in range(3):
            an = t * 2 + k * 2.1
            d.arc([P(220), P(620), P(860), P(780)], math.degrees(an) % 360, math.degrees(an) % 360 + 40, fill=YEL + (220,), width=I(10))
        gauge(img, 540, 1200, 170, eo(clamp((t - st(1) - 0.6) / 1.5)), "", t)
        counter(d, lambda v: f"{int(v):,} km/h", 540, 1160, t, st(1) + 0.6, 1.5, 70, YEL, 1670)
        figure(img, 540, 395 + 8 * math.sin(t * 6), 0.42)
    elif i == 2:
        u = t - st(2); d.rectangle([0, P(1180), P(W), P(H)], fill=(60, 50, 40, 255)); d.rectangle([0, P(1170), P(W), P(1190)], fill=(80, 160, 80, 255))
        go = st(2) + 1.6
        f = lambda k: max(0, t - go - k * 0.25)
        speedlines(d, t, 18, WHITE, dirx=1, a=int(160 * clamp((t - go) / 0.3)))
        house(d, 260 + 900 * f(2) ** 1.6, 1120 - 180 * f(2), 1.3)
        car(d, 560 + 900 * f(1) ** 1.6, 1150 - 260 * f(1), 1.1)
        figure(img, 820 + 900 * f(0) ** 1.6, 1050 - 300 * f(0), 0.55, rot=-200 * f(0), arms=1 if t > go else 0)
        pill(img, 540, 520, "ESTE  →", 70, t, st(2) + 1.0, face=YEL)
        if t > go: stamp(img, "¡VOLANDO!", 540, 760, t, go + 0.8, size=80)
    elif i == 3:
        speedlines(d, t, 34, (200, 230, 255), dirx=1, a=170)
        d.rectangle([0, P(1180), P(W), P(H)], fill=(60, 50, 40, 255))
        for k in range(4): tree(d, 180 + k * 240, 1180, 1.1, bend=0.8 + 0.2 * math.sin(t * 9 + k))
        cx, cy = 540, 640
        for k in range(5):
            an = -t * 6 + k * 1.25
            d.arc([P(cx - 60 - k * 40), P(cy - 60 - k * 40), P(cx + 60 + k * 40), P(cy + 60 + k * 40)], math.degrees(an), math.degrees(an) + 220, fill=(220, 240, 255, 200), width=I(16))
        pill(img, 540, 900, "VIENTOS DE 1,670 km/h", 56, t, st(3) + 0.8, face=CYAN)
    elif i == 4:
        u = t - st(4)
        for k in range(7):
            bx = 120 + k * 140; bh = 160 + (k * 73) % 220
            d.rectangle([P(bx - 50), P(1200 - bh), P(bx + 50), P(1200)], fill=(70, 80, 110, 255))
            for wy in range(int(1200 - bh + 20), 1180, 40): d.rectangle([P(bx - 30), P(wy), P(bx - 10), P(wy + 20)], fill=(255, 220, 120, 200))
        front = -300 + 1500 * eo(clamp(u / 2.6))
        pts = [(P(-50), P(H))]
        for k in range(60):
            x = front - 1400 + k * 30
            yy = 1300 - 900 * math.exp(-((x - front + 150) / 260) ** 2) - 60 * math.sin(x / 50 + t * 6)
            pts.append((P(x), P(yy)))
        pts.append((P(front + 400), P(H)))
        d.polygon(pts, fill=(30, 110, 210, 235))
        d.line(pts[1:-1], fill=(220, 240, 255, 255), width=I(12))
        if u > 1.2: stamp(img, "OLAS GIGANTES", 540, 480, t, st(4) + 1.2, size=78, face=(40, 120, 230))
    elif i == 5:
        night = clamp((t - st(5) - 4.2) / 1.0)
        bgc = (int(255 * (1 - night) * 0.3 + 6), int(120 * (1 - night) * 0.3 + 10), int(200 * (1 - night) * 0.3 + 40))
        if night > 0: d.rectangle([0, 0, P(W), P(H)], fill=(0, 0, 20, int(150 * night)))
        lx = -0.9 + 1.8 * night
        put_sphere(img, 540, 760, 260, 0.6, light=(lx * -1 if night else -0.9, -0.2, 0.5), night_lights=True)
        if night < 1: sun(d, 160 + 760 * night, 400, 70, t)
        if night > 0: moon(d, 900, 400, 60, (10, 12, 40))
        text(d, (540, 1150), "1 DÍA = 1 AÑO", 90, YEL)
        pill(img, 300, 1290, "6 MESES DE SOL", 40, t, st(5) + 3.0, face=YEL)
        pill(img, 780, 1290, "6 MESES DE NOCHE", 40, t, st(5) + 4.6, face=(120, 130, 255), fg=WHITE)
    elif i == 6:
        put_sphere(img, 540, 650, 230, t * 0.6)
        pill(img, 540, 330, "✓ CASI IMPOSIBLE", 54, t, st(6) + 0.3, face=GREEN)
        share_plane(img, t, st(6) + 1.6, y=1000)
        if t > en(6) - 1.4: text(d, (540, 1290), "¿QUÉ PASARÍA SI…", 70, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

# =============== DATOS ===============
def octopus(img, x, y, s, t):
    d = ImageDraw.Draw(img, "RGBA")
    col = (190, 80, 200)
    for k in range(8):
        a0 = math.radians(200 + k * 20)
        pts = []
        for j in range(16):
            u = j / 15
            px = x + math.cos(a0) * (60 + 260 * u) * s * 0.9 + 30 * s * math.sin(t * 3 + k + u * 5)
            py = y + 60 * s + (40 + 240 * u) * s * 0.9 * abs(math.sin(a0) + 0.6)
            pts.append((P(px), P(py)))
        d.line(pts, fill=col + (255,), width=I(34 * s), joint="curve")
    d.ellipse([P(x - 170 * s), P(y - 230 * s), P(x + 170 * s), P(y + 110 * s)], fill=col + (255,))
    for sx in (-1, 1):
        d.ellipse([P(x + sx * 70 * s - 34 * s), P(y - 10 * s - 34 * s), P(x + sx * 70 * s + 34 * s), P(y - 10 * s + 34 * s)], fill=WHITE + (255,))
        d.ellipse([P(x + sx * 70 * s - 14 * s), P(y - 10 * s - 14 * s), P(x + sx * 70 * s + 14 * s), P(y - 10 * s + 14 * s)], fill=INK + (255,))
def jar(d, x, y, s, t):
    glow(d, x, y, 170 * s, (255, 190, 60), 80)
    d.rounded_rectangle([P(x - 120 * s), P(y - 110 * s), P(x + 120 * s), P(y + 150 * s)], P(50 * s), fill=(240, 170, 40, 245), outline=WHITE + (200,), width=I(5))
    d.rounded_rectangle([P(x - 130 * s), P(y - 160 * s), P(x + 130 * s), P(y - 100 * s)], P(16 * s), fill=(150, 90, 50, 255))
    d.rectangle([P(x - 80 * s), P(y - 20 * s), P(x + 80 * s), P(y + 60 * s)], fill=(250, 240, 210, 255))
    d.text((P(x), P(y + 20 * s)), "MIEL", font=F(BLACK, 40 * s), fill=(150, 90, 50, 255), anchor="mm")
    for k in range(3):
        dy = ((t * 0.6 + k / 3) % 1) * 60
        d.ellipse([P(x + (k - 1) * 60 * s - 10), P(y + 150 * s + dy - 10), P(x + (k - 1) * 60 * s + 10), P(y + 150 * s + dy + 14)], fill=(240, 170, 40, int(255 * (1 - dy / 60))))
def pyramid(d, x, y, s, col=(220, 180, 110)):
    d.polygon([(P(x - 160 * s), P(y)), (P(x + 160 * s), P(y)), (P(x), P(y - 170 * s))], fill=col + (255,))
    d.polygon([(P(x), P(y - 170 * s)), (P(x + 160 * s), P(y)), (P(x + 40 * s), P(y))], fill=tuple(int(c * 0.8) for c in col) + (255,))
def college(d, x, y, s):
    d.rectangle([P(x - 120 * s), P(y - 140 * s), P(x + 120 * s), P(y)], fill=(210, 190, 150, 255))
    for k in range(5): d.rectangle([P(x - 100 * s + k * 48 * s), P(y - 110 * s), P(x - 80 * s + k * 48 * s), P(y - 10 * s)], fill=(150, 130, 100, 255))
    d.polygon([(P(x - 140 * s), P(y - 140 * s)), (P(x + 140 * s), P(y - 140 * s)), (P(x), P(y - 210 * s))], fill=(180, 160, 120, 255))
    d.rectangle([P(x - 20 * s), P(y - 300 * s), P(x + 20 * s), P(y - 190 * s)], fill=(200, 180, 140, 255))
    d.polygon([(P(x - 26 * s), P(y - 300 * s)), (P(x + 26 * s), P(y - 300 * s)), (P(x), P(y - 360 * s))], fill=(180, 160, 120, 255))
def aztec(d, x, y, s):
    for k in range(5):
        w = 160 - k * 28
        d.rectangle([P(x - w * s), P(y - (k + 1) * 44 * s), P(x + w * s), P(y - k * 44 * s)], fill=(150 + k * 12, 120 + k * 8, 90, 255))
    d.rectangle([P(x - 20 * s), P(y - 220 * s), P(x + 20 * s), P(y)], fill=(120, 90, 70, 255))
    d.rectangle([P(x - 40 * s), P(y - 270 * s), P(x + 40 * s), P(y - 220 * s)], fill=(200, 60, 50, 255))
def phone(d, x, y, s):
    d.rounded_rectangle([P(x - 50 * s), P(y - 95 * s), P(x + 50 * s), P(y + 95 * s)], P(18 * s), fill=(30, 30, 36, 255), outline=(200, 200, 210, 255), width=I(4))
    d.rounded_rectangle([P(x - 40 * s), P(y - 80 * s), P(x + 40 * s), P(y + 80 * s)], P(10 * s), fill=(80, 160, 255, 255))
def queen(d, x, y, s):
    d.polygon([(P(x - 60 * s), P(y + 90 * s)), (P(x + 60 * s), P(y + 90 * s)), (P(x + 40 * s), P(y - 10 * s)), (P(x - 40 * s), P(y - 10 * s))], fill=(240, 240, 230, 255))
    d.rectangle([P(x - 55 * s), P(y - 110 * s), P(x + 55 * s), P(y - 10 * s)], fill=(20, 20, 30, 255))
    d.ellipse([P(x - 40 * s), P(y - 100 * s), P(x + 40 * s), P(y - 10 * s)], fill=(200, 150, 110, 255))
    d.polygon([(P(x - 45 * s), P(y - 100 * s)), (P(x + 45 * s), P(y - 100 * s)), (P(x + 30 * s), P(y - 140 * s)), (P(x), P(y - 115 * s)), (P(x - 30 * s), P(y - 140 * s))], fill=(250, 200, 60, 255))
    for sx in (-14, 14): d.line([P(x + sx * s - 10 * s), P(y - 60 * s), P(x + sx * s + 10 * s), P(y - 60 * s)], fill=INK + (255,), width=I(5 * s))

def num_badge(img, n, t, t0):
    a = back((t - t0) / 0.4)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay)
    glow(d, 540, 400, 90, YEL, 120)
    d.ellipse([P(460), P(320), P(620), P(480)], fill=YEL + (255,), outline=WHITE + (255,), width=I(6))
    d.text((P(540), P(402)), str(n), font=F(BLACK, 110), fill=INK + (255,), anchor="mm")
    place(img, lay, 540, 400, a, -8 + 8 * a)

def D_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        text(d, (540, 360), "¿SABÍAS QUE…", 82, YEL, stroke=8)
        for k in range(5):
            a = back((t - 0.2 - k * 0.22) / 0.35)
            if a <= 0.01: continue
            x = 220 + (k % 3) * 320 if k < 3 else 380 + (k - 3) * 320; y = 700 if k < 3 else 1000
            lay = layer(); dd = ImageDraw.Draw(lay)
            last = k == 4 and t > en(0) - 1.8
            if last: glow(dd, x, y, 120, RED, 150)
            dd.rounded_rectangle([P(x - 120), P(y - 120), P(x + 120), P(y + 120)], P(40), fill=(RED if last else (255, 255, 255)) + (255,))
            dd.text((P(x), P(y)), "?" if last else str(k + 1), font=F(BLACK, 130), fill=(WHITE if last else INK) + (255,), anchor="mm")
            place(img, lay, x, y, a * (1 + (0.08 * math.sin(t * 10) if last else 0)))
    elif i == 1:
        octopus(img, 540, 860, 1.25, t)
        for k in range(3):
            pul = 1 + 0.15 * abs(math.sin(t * 6 + k))
            a = clamp((t - st(1) - 1.2 - k * 0.3) / 0.3)
            if a > 0: heart(d, 360 + k * 180, 660, pul * a, (255, 60, 90))
        if t > en(1) - 1.0: stamp(img, "SANGRE AZUL", 540, 1180, t, en(1) - 1.0, size=72, face=(40, 100, 230))
    elif i == 2:
        pyramid(d, 300, 1180, 1.2); pyramid(d, 790, 1180, 0.9)
        jar(d, 540, 900, 1.3, t)
        counter(d, lambda v: f"+{int(v):,} AÑOS", 540, 600, t, st(2) + 1.6, 1.4, 76, YEL, 3000)
        if t > en(2) - 1.0: stamp(img, "¡COMESTIBLE!", 540, 1220, t, en(2) - 1.0, size=72, face=GREEN)
    elif i == 3:
        a1 = back((t - st(3) - 0.5) / 0.4); a2 = back((t - st(3) - 2.2) / 0.4)
        if a1 > 0:
            lay = layer(); college(ImageDraw.Draw(lay), 300, 1020, 1.4); place(img, lay, 300, 900, a1)
            text(d, (300, 1100), "OXFORD", 54, WHITE, a=255 * min(1, a1)); text(d, (300, 1170), "1096", 74, YEL, a=255 * min(1, a1))
        if a2 > 0:
            lay = layer(); aztec(ImageDraw.Draw(lay), 790, 1020, 1.3); place(img, lay, 790, 900, a2)
            text(d, (790, 1100), "AZTECAS", 54, WHITE, a=255 * min(1, a2)); text(d, (790, 1170), "1325", 74, YEL, a=255 * min(1, a2))
        if t > en(3) - 1.0: stamp(img, "+200 AÑOS ANTES", 540, 620, t, en(3) - 1.0, size=64)
    elif i == 4:
        x0, x1, y = 180, 900, 900
        def X(yr): return x0 + (x1 - x0) * (yr + 2560) / (2007 + 2560)
        d.line([P(x0), P(y), P(x1), P(y)], fill=WHITE + (255,), width=I(8))
        for yr, nm, tt, fn in ((-2560, "PIRÁMIDE", 0.3, lambda dd, x: pyramid(dd, x, y - 40, 0.5)), (-30, "CLEOPATRA", 0.9, lambda dd, x: queen(dd, x, y - 120, 0.8)), (2007, "iPHONE", 2.3, lambda dd, x: phone(dd, x, y - 120, 0.7))):
            a = clamp((t - st(4) - tt) / 0.35)
            if a <= 0: continue
            x = X(yr); fn(d, x)
            d.ellipse([P(x - 16), P(y - 16), P(x + 16), P(y + 16)], fill=YEL + (255,))
            text(d, (x, y + 60), nm, 38, WHITE, a=255 * a); text(d, (x, y + 110), str(yr) if yr > 0 else f"{-yr} a.C.", 36, YEL, a=255 * a)
        if t > st(4) + 3.2:
            g = eo(clamp((t - st(4) - 3.2) / 0.8))
            d.line([P(X(-30)), P(y + 170), P(X(-30) + (X(2007) - X(-30)) * g), P(y + 170)], fill=GREEN + (255,), width=I(14))
            d.line([P(X(-30)), P(y + 230), P(X(-30) - (X(-30) - X(-2560)) * g), P(y + 230)], fill=RED + (255,), width=I(14))
            text(d, (X(-30) + 230, y + 200), "2,037", 40, GREEN, a=255 * g, anchor="lm")
            text(d, (X(-30) - 230, y + 270), "2,530", 40, RED, a=255 * g, anchor="rm")
    elif i == 5:
        sun(d, 230, 760, 90, t)
        an = (t - st(5)) * 0.6
        vx, vy = 230 + 520 * math.cos(an * 0.4 - 0.3), 760 + 140 * math.sin(an * 0.4 - 0.3)
        d.ellipse([P(230 - 520), P(760 - 140), P(230 + 520), P(760 + 140)], outline=(255, 255, 255, 60), width=I(3))
        put_sphere(img, vx, vy, 120, t * 0.15, kind="venus", light=(-1, 0, 0.4), atmo=(255, 200, 120))
        text(d, (540, 1060), "DÍA: 243 días", 64, ORANGE if t > st(5) + 2.0 else (120, 120, 120), a=255 * clamp((t - st(5) - 1.6) / 0.3))
        text(d, (540, 1160), "AÑO: 225 días", 64, CYAN if t > st(5) + 4.0 else (120, 120, 120), a=255 * clamp((t - st(5) - 3.6) / 0.3))
        if t > en(5) - 1.0: stamp(img, "DÍA > AÑO", 540, 520, t, en(5) - 1.0, size=86)
    elif i == 6:
        for k in range(5):
            a = back((t - st(6) - 0.2 - k * 0.15) / 0.3)
            if a <= 0.01: continue
            x = 180 + k * 180; y = 560 + 40 * math.sin(t * 3 + k)
            lay = layer(); dd = ImageDraw.Draw(lay)
            dd.rounded_rectangle([P(x - 70), P(y - 60), P(x + 70), P(y + 50)], P(30), fill=WHITE + (255,))
            dd.polygon([(P(x - 30), P(y + 40)), (P(x), P(y + 40)), (P(x - 40), P(y + 90))], fill=WHITE + (255,))
            dd.text((P(x), P(y - 5)), str(k + 1), font=F(BLACK, 70), fill=INK + (255,), anchor="mm")
            place(img, lay, x, y, a)
        pill(img, 540, 760, "COMENTA EL NÚMERO", 50, t, st(6) + 0.8, face=YEL)
        share_plane(img, t, st(6) + 2.4, y=1000)

# =============== AGUJERO ===============
EC = (540, 900); ER = 330
def cross_section(img, t, heat=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    x, y = EC
    glow(d, x, y, ER, (90, 170, 255), 60)
    for r, c in ((ER, (60, 130, 220)), (ER * 0.97, (120, 90, 60)), (ER * 0.9, (210, 90, 40)), (ER * 0.55, (250, 160, 40)), (ER * 0.2, (255, 240, 150))):
        d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=c + (255,))
    d.pieslice([P(x - ER), P(y - ER), P(x + ER), P(y + ER)], 200, 340, fill=(70, 150, 80, 255))
    d.ellipse([P(x - ER * 0.97), P(y - ER * 0.97), P(x + ER * 0.97), P(y + ER * 0.97)], outline=None)
    for r, c in ((ER * 0.9, (210, 90, 40)), (ER * 0.55, (250, 160, 40)), (ER * 0.2, (255, 240, 150))):
        d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=c + (255,))
    if heat > 0: glow(d, x, y, ER * 0.4, (255, 120, 40), int(110 * heat), 5)
    d.rectangle([P(x - 34), P(y - ER - 10), P(x + 34), P(y + ER + 10)], fill=(20, 14, 12, 255))
    d.line([P(x - 34), P(y - ER - 10), P(x - 34), P(y + ER + 10)], fill=(255, 255, 255, 80), width=I(3))
    d.line([P(x + 34), P(y - ER - 10), P(x + 34), P(y + ER + 10)], fill=(255, 255, 255, 80), width=I(3))
def faller(img, ph, t, s=0.42, wave=False):
    y = EC[1] - ER * math.cos(ph) - (40 if ph < 0.05 else 0)
    figure(img, EC[0], y, s, rot=0 if ph < 0.05 or wave else 20 * math.sin(t * 5), arms=0.8, legs=0.5, wave=wave, t=t)
def A_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    u = t - st(i)
    if i == 0:
        cross_section(img, t)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        jump = en(0) - 0.7
        ph = 0 if t < jump else 0.3 * eo((t - jump) / 0.8)
        if t < jump: figure(img, 540, EC[1] - ER - 80, 0.42)
        else: faller(img, ph, t)
        if t > jump: stamp(img, "¡SALTA!", 820, 520, t, jump, size=84, rot=8)
    elif i == 1:
        cross_section(img, t)
        ph = 0.3 + (math.pi / 2 - 0.3) * (u / max(0.1, en(1) - st(1)))
        faller(img, ph, t)
        speedlines(d, t, 10, WHITE, vertical=True, a=110)
        for k in range(4):
            an = k * math.pi / 2 + 0.785
            r0 = ER + 70 + 15 * math.sin(t * 6)
            x0, y0 = EC[0] + math.cos(an) * r0, EC[1] + math.sin(an) * r0
            x1, y1 = EC[0] + math.cos(an) * (ER - 40), EC[1] + math.sin(an) * (ER - 40)
            d.line([P(x0), P(y0), P(x1), P(y1)], fill=YEL + (230,), width=I(10))
            d.ellipse([P(x1 - 14), P(y1 - 14), P(x1 + 14), P(y1 + 14)], fill=YEL + (230,))
        pill(img, 540, 1320, "GRAVEDAD ↓", 50, t, st(1) + 1.6, face=YEL)
    elif i == 2:
        cross_section(img, t)
        figure(img, EC[0], EC[1] + 8 * math.sin(t * 3), 0.42, rot=(u * 90) % 360, arms=1, legs=1)
        speedlines(d, t, 16, WHITE, vertical=True, a=150)
        counter(d, lambda v: f"{int(v):,} km/h", 540, 400, t, st(2) + 0.6, 1.6, 82, YEL, 28000)
        if u > 3.0: stamp(img, "0 KG", 830, 620, t, st(2) + 3.0, size=92, face=CYAN, rot=8)
    elif i == 3:
        cross_section(img, t)
        ph = math.pi / 2 + (math.pi / 2 - 0.25) * eo(u / max(0.1, en(3) - st(3)))
        faller(img, ph, t)
        for k in range(3):
            yy = EC[1] + 120 + k * 70
            d.polygon([(P(620), P(yy)), (P(680), P(yy)), (P(650), P(yy - 50))], fill=RED + (230,))
        pill(img, 540, 1320, "FRENANDO…", 52, t, st(3) + 1.0, face=RED, fg=WHITE)
    elif i == 4:
        cross_section(img, t)
        ph = math.pi - 0.25 + 0.25 * eo(min(1, u / 0.8))
        faller(img, ph, t, wave=u > 2.6)
        counter(d, lambda v: f"{int(v):02d}:00", 540, 430, t, st(4) + 0.4, 1.8, 96, YEL, 38)
        text(d, (540, 340), "MINUTOS", 40, WHITE, a=255 * clamp((t - st(4) - 0.4) / 0.3))
        if u > 3.2: pill(img, 800, 1180, "¡HOLA!", 54, t, st(4) + 3.2, face=GREEN)
    elif i == 5:
        cross_section(img, t)
        ph = (u * 2.4) % (2 * math.pi)
        faller(img, ph, t)
        text(d, (540, 420), "∞", 170, YEL)
        pill(img, 540, 1320, "IDA Y VUELTA", 56, t, st(5) + 0.6, face=YEL)
    elif i == 6:
        cross_section(img, t, heat=0.6 + 0.4 * math.sin(t * 4))
        pill(img, 300, 360, "SIN AIRE", 46, t, st(6) + 0.3, face=CYAN)
        pill(img, 780, 360, "MILES DE °C", 46, t, st(6) + 1.3, face=ORANGE)
        share_plane(img, t, st(6) + 2.2, y=1020)
        if t > en(6) - 1.4: text(d, (540, 1320), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))


# =============== LUNA ===============
def clockf(d, x, y, r, ang, col=WHITE):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(20, 24, 40, 255), outline=col + (255,), width=I(8))
    for k in range(12):
        a = k / 12 * 6.283
        d.line([P(x + math.sin(a) * r * 0.8), P(y - math.cos(a) * r * 0.8), P(x + math.sin(a) * r * 0.92), P(y - math.cos(a) * r * 0.92)], fill=col + (255,), width=I(4))
    d.line([P(x), P(y), P(x + math.sin(ang / 12) * r * 0.5), P(y - math.cos(ang / 12) * r * 0.5)], fill=col + (255,), width=I(10))
    d.line([P(x), P(y), P(x + math.sin(ang) * r * 0.78), P(y - math.cos(ang) * r * 0.78)], fill=YEL + (255,), width=I(6))
def flash(d, x, y, t, t0, col=WHITE):
    q = (t - t0) / 0.6
    if not (0 <= q < 1): return
    r = 40 + 500 * eo(q)
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], outline=col + (int(255 * (1 - q)),), width=I(20 * (1 - q) + 2))
    glow(d, x, y, 120 * (1 - q) + 10, col, int(220 * (1 - q)))
def L_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        put_sphere(img, 400, 960, 260, t * 0.5)
        gone = en(0) - 0.7
        if t < gone: put_sphere(img, 820, 560, 95, 0.3, kind="moon", light=(-0.7, 0.2, 0.7), atmo=(200, 200, 220))
        flash(d, 820, 560, t, gone)
        text(d, (540, 330), "¿QUÉ PASARÍA SI…", 82, YEL, stroke=8)
        if t > gone: stamp(img, "¡PUF!", 820, 560, t, gone + 0.05, size=100, rot=8)
    elif i == 1:
        dk = clamp((t - st(1) - 0.3) / 1.5)
        d.rectangle([0, 0, P(W), P(H)], fill=(0, 0, 8, int(170 * dk)))
        r2 = np.random.RandomState(4)
        for k in range(90):
            x, y = r2.rand() * W, 250 + r2.rand() * 900
            a = int((120 + 120 * math.sin(t * 3 + k)) * dk)
            d.ellipse([P(x - 3), P(y - 3), P(x + 3), P(y + 3)], fill=(255, 255, 255, a))
        if dk < 1: put_sphere(img, 780, 520, 90, 0.3, kind="moon", light=(-0.7, 0.2, 0.7), atmo=(200, 200, 220))
        if dk < 1: d.ellipse([P(680), P(420), P(880), P(620)], fill=(0, 0, 8, int(255 * dk)))
        for k in range(6):
            bx = 100 + k * 180; bh = 120 + (k * 53) % 150
            d.rectangle([P(bx - 70), P(1250 - bh), P(bx + 70), P(1250)], fill=(34, 40, 70, 255))
            d.rectangle([P(bx - 30), P(1250 - bh + 30), P(bx - 10), P(1250 - bh + 50)], fill=(255, 210, 120, int(200 * (1 - 0.5 * dk))))
        pill(img, 540, 1330, "NOCHES OSCURAS", 50, t, st(1) + 1.6, face=(120, 130, 255), fg=WHITE)
    elif i == 2:
        u = t - st(2); amp = 170 if u < 3.2 else 170 - 113 * eo(clamp((u - 3.2) / 1.0))
        lvl = 960 + amp * math.sin(t * 2.4)
        d.polygon([(P(0), P(1250)), (P(1080), P(820)), (P(1080), P(1250))], fill=(230, 200, 140, 255))
        pts = [(P(0), P(H))] + [(P(x), P(lvl + 14 * math.sin(x / 60 + t * 4))) for x in range(0, 1100, 20)] + [(P(1080), P(H))]
        d.polygon(pts, fill=(40, 120, 220, 230)); d.line(pts[1:-1], fill=(220, 240, 255, 255), width=I(8))
        put_sphere(img, 860, 420, 70, 0.3, kind="moon", light=(-0.7, 0.2, 0.7), atmo=(200, 200, 220)) if u < 3.2 else None
        pill(img, 300, 430, "MAREAS", 52, t, st(2) + 0.6, face=CYAN)
        if u > 3.2: stamp(img, "÷ 3", 760, 430, t, st(2) + 3.2, size=100)
    elif i == 3:
        u = t - st(3); wob = 0 if u < 3.4 else 28 * math.sin((u - 3.4) * 3.5) * clamp((u - 3.4) / 0.6)
        ang = 23.4 + wob
        sp = sphere(250, t * 0.8, "earth").rotate(-ang + 18, resample=Image.BICUBIC)
        glow(d, 540, 820, 250, (90, 170, 255), 70, 8)
        img.alpha_composite(sp, (int(P(540) - sp.width / 2), int(P(820) - sp.height / 2)))
        a = math.radians(ang)
        d.line([P(540 - math.sin(a) * 360), P(820 - math.cos(a) * 360), P(540 + math.sin(a) * 360), P(820 + math.cos(a) * 360)], fill=YEL + (255,), width=I(8))
        text(d, (540, 330), f"{ang:.1f}°", 90, YEL if u < 3.4 else RED)
        if u > 3.4: stamp(img, "¡SE TAMBALEA!", 540, 1270, t, st(3) + 3.6, size=70)
    elif i == 4:
        d.rectangle([P(40), P(360), P(530), P(1260)], fill=(150, 210, 255, 255)); d.rectangle([P(550), P(360), P(1040), P(1260)], fill=(60, 70, 110, 255))
        d.rectangle([P(40), P(1050), P(530), P(1260)], fill=(240, 248, 255, 255))
        for k in range(12):
            an = k / 12 * 6.283 + t * 0.4
            d.line([P(285 + math.cos(an) * 96), P(560 + math.sin(an) * 96), P(285 + math.cos(an) * 124), P(560 + math.sin(an) * 124)], fill=(255, 200, 40, 255), width=I(10))
        d.ellipse([P(205), P(480), P(365), P(640)], fill=(255, 210, 60, 255))
        d.polygon([(P(550), P(1260)), (P(550), P(1080)), (P(760), P(1000)), (P(1040), P(1100)), (P(1040), P(1260))], fill=(230, 190, 120, 255))
        r2 = np.random.RandomState(9)
        for k in range(40):
            x = 560 + r2.rand() * 470; y = 380 + ((r2.rand() * 900 + t * 120 * (0.6 + r2.rand())) % 860)
            d.ellipse([P(x - 6), P(y - 6), P(x + 6), P(y + 6)], fill=(255, 255, 255, 230))
        a1, a2 = clamp((t - st(4) - 1.6) / 0.3), clamp((t - st(4) - 3.6) / 0.3)
        text(d, (285, 1150), "ANTÁRTIDA", 44, INK, a=255 * a1, stroke=0); text(d, (795, 1170), "DESIERTO", 44, INK, a=255 * a2, stroke=0)
    elif i == 5:
        put_sphere(img, 260, 820, 170, t * 0.5)
        mx = 830 + 30 * eo(clamp((t - st(5) - 1.5) / 2))
        put_sphere(img, mx, 820, 70, 0.3, kind="moon", light=(-0.9, 0, 0.5), atmo=(200, 200, 220))
        d.line([P(440), P(1000), P(mx), P(1000)], fill=WHITE + (180,), width=I(4))
        counter(d, lambda v: f"+{v:.1f} cm / AÑO", 540, 480, t, st(5) + 2.0, 1.2, 76, YEL, 3.8)
        pill(img, 540, 1250, "= LO QUE CRECEN TUS UÑAS", 46, t, en(5) - 1.6, face=YEL)
    elif i == 6:
        put_sphere(img, 540, 620, 200, 0.4 + t * 0.1, kind="moon", light=(-0.6, -0.3, 0.7), atmo=(200, 200, 220))
        share_plane(img, t, st(6) + 0.6, y=1000)
        if t > en(6) - 1.4: text(d, (540, 1290), "¿QUÉ PASARÍA SI…", 70, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

# =============== CUERPO ===============
def bone(d, x, y, s, rot=0):
    a = math.radians(rot); c, si = math.cos(a), math.sin(a)
    def Q(px, py): return (P(x + (px * c - py * si) * s), P(y + (px * si + py * c) * s))
    d.line([Q(-60, 0), Q(60, 0)], fill=(245, 240, 225, 255), width=I(26 * s))
    for px in (-60, 60):
        for py in (-14, 14):
            cx_, cy_ = Q(px, py); r = P(18 * s)
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(245, 240, 225, 255))
def brain(d, x, y, s):
    for k, (dx, dy, r) in enumerate(((-90, -20, 110), (60, -40, 120), (-20, 50, 110), (100, 50, 90), (-120, 60, 80))):
        d.ellipse([P(x + (dx - r) * s), P(y + (dy - r) * s), P(x + (dx + r) * s), P(y + (dy + r) * s)], fill=(250, 150, 180, 255))
    for k in range(6):
        d.arc([P(x - 160 * s + k * 50 * s), P(y - 100 * s), P(x - 80 * s + k * 50 * s), P(y + 60 * s)], 200, 340, fill=(200, 90, 130, 255), width=I(8 * s))
def C_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    u = t - st(i)
    if i == 0:
        text(d, (540, 330), "¿SABÍAS QUE…", 82, YEL, stroke=8)
        figure(img, 540, 900, 2.3, col=(90, 140, 255))
        for k, (x, y) in enumerate(((540, 560), (360, 780), (720, 780), (470, 1080), (620, 1080))):
            a = back((t - 0.4 - k * 0.25) / 0.3)
            if a <= 0.01: continue
            glow(d, x, y, 34 * a, YEL, 140)
            d.ellipse([P(x - 30 * a), P(y - 30 * a), P(x + 30 * a), P(y + 30 * a)], fill=YEL + (255,))
            text(d, (x, y), str(k + 1), 36 * a, INK, stroke=0)
    elif i == 1:
        sun(d, 300, 520, 50, t); moon(d, 790, 520, 45, THEME[1])
        figure(img, 300, 900, 1.05, col=(255, 160, 60)); figure(img, 790, 920, 1.0, col=(120, 120, 255))
        d.line([P(170), P(690), P(920), P(690)], fill=YEL + (200,), width=I(4))
        if u > 1.4: pill(img, 300, 1240, "+1 cm", 60, t, st(1) + 1.4, face=GREEN)
    elif i == 2:
        n_ = int(300 - 94 * eo(clamp((u - 2.4) / 1.6)))
        for k in range(min(30, n_ // 10)):
            bone(d, 160 + (k % 6) * 150, 560 + (k // 6) * 120, 0.7, rot=(k * 37) % 180)
        text(d, (540, 1240), str(n_), 130, YEL if n_ > 206 else GREEN)
        text(d, (540, 1330), "HUESOS", 44, WHITE)
    elif i == 3:
        pul = 1 + 0.12 * max(0, math.sin(t * 7.3)) ** 6
        glow(d, 540, 760, 200 * pul, RED, 110)
        heart(d, 540, 760, 4.2 * pul, (235, 40, 70))
        pts = []
        for k in range(60):
            x = 100 + k * 15; ph = (x / 300 - t * 1.4) % 1
            y = 1130 - (180 if 0.48 < ph < 0.5 else (-60 if 0.5 < ph < 0.52 else 0))
            pts.append((P(x), P(y)))
        d.line(pts, fill=GREEN + (255,), width=I(6))
        counter(d, lambda v: f"{int(v):,}", 540, 1270, t, st(3) + 0.8, 2.0, 110, YEL, 100000)
    elif i == 4:
        L_ = 120 + 820 * eo(clamp((u - 1.2) / 2.0))
        d.ellipse([P(50), P(700), P(250), P(900)], fill=(120, 200, 255, 120), outline=CYAN + (255,), width=I(4))
        for k in range(int(L_ / 12)):
            x = 150 + k * 12
            y1 = 800 + 60 * math.sin(k * 0.35 + t * 3); y2 = 800 - 60 * math.sin(k * 0.35 + t * 3)
            if k % 3 == 0: d.line([P(x), P(y1), P(x), P(y2)], fill=(255, 255, 255, 140), width=I(3))
            d.ellipse([P(x - 7), P(y1 - 7), P(x + 7), P(y1 + 7)], fill=CYAN + (255,))
            d.ellipse([P(x - 7), P(y2 - 7), P(x + 7), P(y2 + 7)], fill=(255, 90, 200, 255))
        if u > 3.0: stamp(img, "≈ 2 METROS", 540, 1150, t, st(4) + 3.0, size=80, face=(40, 160, 230))
    elif i == 5:
        brain(d, 540, 640, 1.3)
        a = clamp((u - 1.2) / 0.4); b = clamp((u - 3.2) / 0.4)
        d.rounded_rectangle([P(140), P(1000), P(140 + 760 * 0.1 * a), P(1060)], P(20), fill=CYAN + (255,))
        d.rounded_rectangle([P(140), P(1140), P(140 + 760 * b), P(1200)], P(20), fill=YEL + (255,))
        text(d, (140, 960), "PESO: 2%", 44, CYAN, a=255 * a, anchor="lm"); text(d, (140, 1100), "ENERGÍA: 20%", 44, YEL, a=255 * b, anchor="lm")
    elif i == 6:
        D_scene(6, img, t, q)

# =============== LUZ ===============
def beam(d, x0, y0, x1, y1, q, col=(255, 250, 200)):
    if q <= 0: return
    xe, ye = x0 + (x1 - x0) * min(1, q), y0 + (y1 - y0) * min(1, q)
    for w, a in ((40, 40), (22, 90), (8, 255)):
        d.line([P(x0), P(y0), P(xe), P(ye)], fill=col + (a,), width=I(w))
    glow(d, xe, ye, 26, col, 200)
def LZ_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA")
    u = t - st(i)
    if i == 0:
        speedlines(d, t * 2, 30, (200, 220, 255), dirx=1, a=160)
        x = 100 + 880 * ((t * 0.6) % 1)
        beam(d, x - 600, 820, x, 820, 1)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.2: stamp(img, "LUZ", 540, 1100, t, en(0) - 1.2, size=110, face=(255, 190, 40))
    elif i == 1:
        put_sphere(img, 540, 820, 260, t * 0.4)
        laps = 7.5 * eo(clamp((u - 2.6) / 3.0)); an = laps * 6.283
        for k in range(10):
            a2 = an - k * 0.12
            x, y = 540 + math.cos(a2) * 330, 820 + math.sin(a2) * 110
            d.ellipse([P(x - 14 + k), P(y - 14 + k), P(x + 14 - k), P(y + 14 - k)], fill=(255, 250, 200, 255 - k * 22))
        counter(d, lambda v: f"{int(v):,} km/s", 540, 420, t, st(1) + 0.4, 1.4, 70, YEL, 299792)
        if u > 2.6: text(d, (540, 1240), f"{laps:.1f} VUELTAS", 80, CYAN)
    elif i == 2:
        put_sphere(img, 220, 820, 150, t * 0.4); put_sphere(img, 900, 820, 50, 0.3, kind="moon", light=(-0.9, 0, 0.5), atmo=(200, 200, 220))
        qq = clamp((u - 0.6) / 1.3); beam(d, 370, 820, 850, 820, qq)
        text(d, (540, 1150), f"{1.3 * qq:.1f} s", 110, YEL)
    elif i == 3:
        sun(d, 80, 820, 260, t)
        put_sphere(img, 920, 820, 70, t * 0.4, light=(-1, 0, 0.4))
        qq = clamp((u - 0.4) / 2.5); beam(d, 340, 820, 850, 820, qq, (255, 230, 120))
        counter(d, lambda v: f"{int(v)}:{int((v % 1) * 60):02d} min", 540, 1150, t, st(3) + 0.4, 2.5, 96, YEL, 8.33)
        if u > 3.4: pill(img, 540, 1290, "LUZ DEL PASADO", 50, t, st(3) + 3.4, face=ORANGE)
    elif i == 4:
        r2 = np.random.RandomState(2)
        for k in range(120):
            x, y = r2.rand() * W, 250 + r2.rand() * 1050
            d.ellipse([P(x - 2), P(y - 2), P(x + 2), P(y + 2)], fill=(255, 255, 255, int(150 + 100 * math.sin(t * 2 + k))))
        glow(d, 880, 540, 40, (255, 120, 80), 200); d.ellipse([P(860), P(520), P(900), P(560)], fill=(255, 180, 140, 255))
        put_sphere(img, 180, 1050, 60, t * 0.4)
        for k in range(30):
            x = 180 + (880 - 180) * k / 30; y = 1050 + (540 - 1050) * k / 30
            if k % 2 == 0: d.ellipse([P(x - 5), P(y - 5), P(x + 5), P(y + 5)], fill=(255, 255, 255, 150))
        qq = clamp((u - 0.6) / 4.0); beam(d, 180, 1050, 180 + 700 * qq, 1050 - 510 * qq, qq)
        text(d, (880, 640), "PRÓXIMA CENTAURI", 34, WHITE, anchor="mm")
        counter(d, lambda v: f"{v:.1f} AÑOS", 540, 1240, t, en(4) - 2.0, 1.2, 100, YEL, 4.2)
    elif i == 5:
        clockf(d, 300, 760, 170, u * 0.6, CYAN); clockf(d, 780, 760, 170, u * 14, RED)
        text(d, (300, 1000), "TÚ", 60, CYAN); text(d, (780, 1000), "LA TIERRA", 60, RED)
        figure(img, 300, 1130, 0.38, col=(80, 200, 255)); figure(img, 780, 1130, 0.38, col=(255, 90, 90))
        if u > 4.0: stamp(img, "¡MÁS VIEJOS!", 780, 500, t, st(5) + 4.0, size=64, rot=6)
    elif i == 6:
        pill(img, 540, 380, "NADA CON MASA LLEGA", 50, t, st(6) + 0.3, face=RED, fg=WHITE)
        beam(d, 0, 700, 1080, 700, 1)
        share_plane(img, t, st(6) + 2.0, y=1000)
        if t > en(6) - 1.4: text(d, (540, 1290), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))


# =============== NOTICIAS ===============
def stars(d, t, n=120, seed=2, y0=200, y1=1350):
    r2 = np.random.RandomState(seed)
    for k in range(n):
        x, y = r2.rand() * W, y0 + r2.rand() * (y1 - y0)
        d.ellipse([P(x - 2), P(y - 2), P(x + 2), P(y + 2)], fill=(255, 255, 255, int(140 + 100 * math.sin(t * 2 + k))))
def probe(d, x, y, s, t=0):
    d.line([P(x - 140 * s), P(y + 10 * s), P(x + 160 * s), P(y - 30 * s)], fill=(200, 200, 210, 255), width=I(6 * s))
    d.line([P(x), P(y), P(x - 20 * s), P(y + 170 * s)], fill=(200, 200, 210, 255), width=I(5 * s))
    d.rectangle([P(x - 40 * s), P(y - 10 * s), P(x + 40 * s), P(y + 40 * s)], fill=(180, 150, 90, 255))
    d.ellipse([P(x - 110 * s), P(y - 120 * s), P(x + 110 * s), P(y - 20 * s)], fill=(240, 240, 245, 255), outline=(150, 150, 160, 255), width=I(4))
    d.ellipse([P(x - 14 * s), P(y - 84 * s), P(x + 14 * s), P(y - 56 * s)], fill=(150, 150, 160, 255))
    glow(d, x + 160 * s, y - 30 * s, 10 * s, (255, 120, 80), 160, 3)
def golden_disc(d, x, y, r, t):
    glow(d, x, y, r, (255, 200, 80), 90)
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(230, 180, 60, 255), outline=(255, 230, 140, 255), width=I(6))
    for k in range(6): d.ellipse([P(x - r * (0.9 - k * 0.12)), P(y - r * (0.9 - k * 0.12)), P(x + r * (0.9 - k * 0.12)), P(y + r * (0.9 - k * 0.12))], outline=(200, 150, 40, 255), width=I(3))
    a = t * 2; d.line([P(x + math.cos(a) * r * 0.3), P(y + math.sin(a) * r * 0.3), P(x + math.cos(a) * r * 0.85), P(y + math.sin(a) * r * 0.85)], fill=(255, 250, 220, 200), width=I(8))
    d.ellipse([P(x - r * 0.18), P(y - r * 0.18), P(x + r * 0.18), P(y + r * 0.18)], fill=(120, 80, 20, 255))
def envelope(d, x, y, s, col=WHITE):
    d.rectangle([P(x - 60 * s), P(y - 40 * s), P(x + 60 * s), P(y + 40 * s)], fill=col + (255,), outline=INK + (255,), width=I(3))
    d.line([P(x - 60 * s), P(y - 40 * s), P(x), P(y + 5 * s), P(x + 60 * s), P(y - 40 * s)], fill=INK + (255,), width=I(4))
def V_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i); stars(d, t)
    if i == 0:
        put_sphere(img, 200, 1150, 110, t * 0.4)
        px, py = 300 + 520 * eo(clamp(t / 3)), 1050 - 520 * eo(clamp(t / 3))
        for k in range(20): d.ellipse([P(px - 6 * k * 2.5 - 5), P(py + 6 * k * 2.5 - 5), P(px - 6 * k * 2.5 + 5), P(py + 6 * k * 2.5 + 5)], fill=(255, 255, 255, 180 - k * 8))
        probe(d, px, py, 0.8)
        text(d, (540, 320), "ÚLTIMA HORA", 84, RED, stroke=8)
        if t > en(0) - 0.8: stamp(img, "¡RÉCORD!", 540, 820, t, en(0) - 0.8, size=110)
    elif i == 1:
        probe(d, 540, 760, 1.4 + 0.02 * math.sin(t * 2))
        counter(d, lambda v: f"{int(1977 + v)}", 540, 1150, t, st(1) + 0.4, 2.4, 140, YEL, 49)
        if u > 3.0: pill(img, 540, 1300, "49 AÑOS VIAJANDO", 50, t, st(1) + 3.0, face=CYAN)
    elif i == 2:
        put_sphere(img, 160, 820, 90, t * 0.4); probe(d, 900, 800, 0.5)
        qq = clamp((u - 0.4) / (en(2) - st(2) - 1.0))
        x = 260 + 560 * qq
        d.line([P(260), P(820), P(x), P(820)], fill=(255, 250, 200, 200), width=I(8)); glow(d, x, 820, 20, (255, 250, 200), 200)
        clockf(d, 540, 520, 110, qq * 6.283 * 24, YEL)
        text(d, (540, 1040), f"{int(24 * qq):02d} HORAS", 90, YEL)
        if u > en(2) - st(2) - 1.2: stamp(img, "1 DÍA LUZ", 540, 1250, t, en(2) - 1.2, size=84, face=(40, 120, 230))
    elif i == 3:
        probe(d, 540, 720, 0.9)
        counter(d, lambda v: f"{int(v):,}", 540, 1040, t, st(3) + 0.2, 2.2, 86, YEL, 25900000000)
        text(d, (540, 1150), "KILÓMETROS", 56, WHITE)
    elif i == 4:
        put_sphere(img, 160, 820, 90, t * 0.4); probe(d, 900, 800, 0.5)
        q1 = clamp((u - 0.3) / 1.8); q2 = clamp((u - 2.6) / 1.8)
        if q1 < 1: envelope(d, 260 + 560 * q1, 820, 0.8)
        if q2 > 0: envelope(d, 820 - 560 * q2, 900, 0.8, YEL)
        pill(img, 300, 520, "HOY → MAÑANA", 50, t, st(4) + 0.6, face=CYAN)
        if u > 2.6: pill(img, 780, 1150, "+1 DÍA DE VUELTA", 46, t, st(4) + 2.6, face=YEL)
    elif i == 5:
        if u < 2.2:
            sun(d, 400, 820, 40, t)
            for k, r in enumerate((90, 140, 200, 270, 330)):
                d.ellipse([P(400 - r), P(820 - r * 0.6), P(400 + r), P(820 + r * 0.6)], outline=(255, 255, 255, 70), width=I(3))
            probe(d, 820 + 60 * u, 560 - 40 * u, 0.45)
            pill(img, 540, 1250, "FUERA DEL SISTEMA SOLAR", 46, t, st(5) + 0.4, face=CYAN)
        else:
            golden_disc(d, 540, 800, 260, t)
            if u > 3.4: pill(img, 540, 1200, "SONIDOS DE LA TIERRA", 50, t, st(5) + 3.4, face=YEL)
    elif i == 6:
        probe(d, 540, 620, 0.9 - 0.4 * clamp(u / 5))
        share_plane(img, t, st(6) + 0.4, y=1000)
        if t > en(6) - 1.2: text(d, (540, 1290), "↻ OTRA VEZ", 66, YEL, a=255 * clamp((t - en(6) + 1.2) / 0.4))

def synth(d, t):
    for k in range(9):
        r = 260 - k * 3
    glow(d, 540, 760, 260, (255, 120, 120), 70)
    for k in range(40):
        y = 500 + k * 13
        w = math.sqrt(max(0, 260 ** 2 - (y - 760) ** 2))
        if (k % 6) < 4 or y < 700: d.line([P(540 - w), P(y), P(540 + w), P(y)], fill=(255, int(220 - k * 3), int(80 + k * 2), 255), width=I(13))
    d.rectangle([0, P(1020), P(W), P(H)], fill=(30, 6, 50, 255))
    for k in range(-10, 11): d.line([P(540 + k * 40), P(1020), P(540 + k * 300), P(1600)], fill=(255, 60, 200, 160), width=I(3))
    for k in range(8):
        y = 1020 + ((k + (t * 1.5) % 1) ** 2) * 12
        d.line([0, P(y), P(W), P(y)], fill=(255, 60, 200, 160), width=I(3))
    for x, h in ((130, 1.1), (950, 1.0)):
        d.line([P(x), P(1030), P(x + 30), P(1030 - 330 * h)], fill=(20, 4, 30, 255), width=I(22))
        for k in range(6):
            a = math.radians(200 + k * 28)
            d.line([P(x + 30), P(1030 - 330 * h), P(x + 30 + math.cos(a) * 150), P(1030 - 330 * h + math.sin(a) * 90 + 40)], fill=(20, 4, 30, 255), width=I(20))
def pad(d, x, y, s):
    d.rounded_rectangle([P(x - 160 * s), P(y - 70 * s), P(x + 160 * s), P(y + 70 * s)], P(60 * s), fill=(30, 30, 40, 255), outline=(255, 60, 200, 255), width=I(5))
    d.ellipse([P(x - 130 * s), P(y - 20 * s), P(x - 70 * s), P(y + 40 * s)], fill=(70, 70, 90, 255))
    d.ellipse([P(x + 30 * s), P(y - 20 * s), P(x + 90 * s), P(y + 40 * s)], fill=(70, 70, 90, 255))
    for k, (dx, dy) in enumerate(((100, -40), (130, -10), (70, -10), (100, 20))):
        d.ellipse([P(x + dx * s - 12 * s), P(y + dy * s - 12 * s), P(x + dx * s + 12 * s), P(y + dy * s + 12 * s)], fill=(CYAN, RED, GREEN, YEL)[k] + (255,))
def calcard(img, x, y, top, big, t, t0, cross=False, ok=False):
    a = back((t - t0) / 0.35)
    if a <= 0.01: return
    lay = layer(); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([P(x - 140), P(y - 130), P(x + 140), P(y + 130)], P(26), fill=WHITE + (255,))
    dd.rounded_rectangle([P(x - 140), P(y - 130), P(x + 140), P(y - 60)], P(26), fill=RED + (255,))
    dd.text((P(x), P(y - 95)), top, font=F(BLACK, 40), fill=WHITE + (255,), anchor="mm")
    dd.text((P(x), P(y + 30)), big, font=F(BLACK, 76), fill=INK + (255,), anchor="mm")
    place(img, lay, x, y, a)
    d = ImageDraw.Draw(img, "RGBA")
    if cross and t > t0 + 0.8:
        d.line([P(x - 130), P(y - 120), P(x + 130), P(y + 120)], fill=RED + (255,), width=I(18)); d.line([P(x + 130), P(y - 120), P(x - 130), P(y + 120)], fill=RED + (255,), width=I(18))
    if ok and t > t0 + 0.6: stamp(img, "✓", x + 110, y - 120, t, t0 + 0.6, size=70, face=GREEN, rot=0)
def G_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        synth(d, t); pad(d, 540, 1250, 1.3)
        text(d, (540, 330), "¡YA SALIÓ!", 96, YEL, stroke=8)
        if t > en(0) - 1.0: stamp(img, "ANTES QUE TÚ", 540, 620, t, en(0) - 1.0, size=72)
    elif i == 1:
        synth(d, t)
        a1 = clamp((u - 0.3) / 0.3); a2 = clamp((u - 1.4) / 0.3)
        text(d, (300, 520), "GTA V", 90, CYAN, a=255 * a1); text(d, (300, 620), "2013", 70, WHITE, a=255 * a1)
        text(d, (780, 520), "GTA VI", 90, (255, 90, 200), a=255 * a2); text(d, (780, 620), "2026", 70, WHITE, a=255 * a2)
        counter(d, lambda v: f"{int(v)} AÑOS", 540, 1250, t, st(1) + 2.2, 1.4, 110, YEL, 13)
    elif i == 2:
        calcard(img, 220, 760, "PLAN 1", "2025", t, st(2) + 0.4, cross=True)
        calcard(img, 540, 760, "PLAN 2", "MAYO", t, st(2) + 1.8, cross=True)
        calcard(img, 860, 760, "FINAL", "19 NOV", t, en(2) - 1.6, ok=True)
        if u > 2.6: pill(img, 540, 1100, "2 RETRASOS", 56, t, st(2) + 2.6, face=RED, fg=WHITE)
    elif i == 4:
        lay = layer(); dd = ImageDraw.Draw(lay)
        dd.polygon([(P(330), P(520)), (P(760), P(520)), (P(820), P(620)), (P(760), P(720)), (P(330), P(720))], fill=YEL + (255,))
        dd.ellipse([P(730), P(605), P(760), P(635)], fill=INK + (255,))
        dd.text((P(540), P(620)), "$79.99", font=F(BLACK, 110), fill=INK + (255,), anchor="mm")
        place(img, lay, 560, 620, back((u - 0.3) / 0.4), -4)
        for k, (lab, ok, tt) in enumerate((("PS5", True, 1.8), ("XBOX", True, 2.6), ("PC", False, 4.4))):
            a = clamp((u - tt) / 0.3)
            if a <= 0: continue
            x = 220 + k * 320
            d.rounded_rectangle([P(x - 120), P(900), P(x + 120), P(1120)], P(30), fill=(40, 30, 60, int(255 * a)), outline=((GREEN if ok else RED) + (255,)), width=I(6))
            text(d, (x, 980), lab, 60, WHITE, a=255 * a); text(d, (x, 1070), "✓" if ok else "✗", 70, GREEN if ok else RED, a=255 * a)
    elif i == 5:
        money_stack(d, 540, 1150, t, st(5) + 0.4)
        counter(d, lambda v: f"£{int(v):,}", 540, 520, t, st(5) + 1.0, 1.8, 100, YEL, 1500)
        text(d, (540, 620), "MILLONES", 56, WHITE, a=255 * clamp((u - 1.0) / 0.3))
        if u > 3.4: stamp(img, "RÉCORD", 540, 780, t, st(5) + 3.4, size=90)
        pill(img, 540, 330, "DESCARGA: 212 GB", 50, t, st(5) + 0.3, face=CYAN)
    elif i == 99:
        synth(d, t)
        qq = clamp((u - 0.4) / 2.6)
        d.rounded_rectangle([P(140), P(1180), P(940), P(1250)], P(35), fill=(255, 255, 255, 60))
        d.rounded_rectangle([P(140), P(1180), P(140 + 800 * qq), P(1250)], P(35), fill=GREEN + (255,))
        text(d, (540, 1110), f"DESCARGANDO {int(qq * 100)}%", 50, WHITE)
        if qq >= 1:
            d.rounded_rectangle([P(470), P(400), P(610), P(520)], P(20), fill=YEL + (255,))
            d.arc([P(490), P(320), P(590), P(440)], 180, 360, fill=YEL + (255,), width=I(18))
            pill(img, 540, 600, "DESDE EL 12 DE NOV", 46, t, st(5) + 3.0, face=CYAN)
    elif i == 3:
        put_sphere(img, 540, 820, 320, -1.2 - 1.6 * clamp(u / 6.0), night_lights=True, light=(0.9 - 1.6 * clamp(u / 6.0), -0.2, 0.4))
        for k, (nm, tt) in enumerate((("NUEVA ZELANDA", 1.6), ("AUSTRALIA", 2.6), ("JAPÓN", 3.4))):
            pill(img, 540, 380 + k * 0, nm, 50, t, st(3) + tt, face=(255, 90, 200), fg=WHITE) if t < st(3) + tt + 0.9 or k == 2 else None
        if u > 4.4: pill(img, 540, 1250, "12:00 a. m. EN CADA PAÍS", 48, t, st(3) + 4.4, face=YEL)
    elif i == 6:
        for k, (lab, col) in enumerate((("SÍ", GREEN), ("NO", RED))):
            a = back((u - 0.3 - k * 0.3) / 0.35)
            if a <= 0.01: continue
            x = 330 + k * 420; lay = layer(); dd = ImageDraw.Draw(lay)
            dd.rounded_rectangle([P(x - 150), P(480), P(x + 150), P(680)], P(50), fill=col + (255,))
            dd.polygon([(P(x - 60), P(660)), (P(x - 10), P(660)), (P(x - 80), P(740))], fill=col + (255,))
            dd.text((P(x), P(580)), lab, font=F(BLACK, 110), fill=WHITE + (255,), anchor="mm")
            place(img, lay, x, 580, a)
        pad(d, 540, 860, 0.9)
        share_plane(img, t, st(6) + 2.0, y=1060)
def money_stack(d, x, y, t, t0):
    for k in range(14):
        a = clamp((t - t0 - k * 0.12) / 0.25)
        if a <= 0: continue
        yy = y - k * 30 - (1 - a) * 300
        d.rounded_rectangle([P(x - 200), P(yy - 40), P(x + 200), P(yy + 40)], P(10), fill=(110, 190, 110, int(255 * a)), outline=(40, 100, 50, int(255 * a)), width=I(4))
        d.ellipse([P(x - 34), P(yy - 30), P(x + 34), P(yy + 30)], outline=(40, 100, 50, int(255 * a)), width=I(4))

def hera_craft(d, x, y, s):
    for sx in (-1, 1):
        xa, xb = sorted((x + sx * 70 * s, x + sx * 220 * s))
        d.rectangle([P(xa), P(y - 30 * s), P(xb), P(y + 30 * s)], fill=(40, 70, 160, 255), outline=(150, 180, 255, 255), width=I(3))
        for k in range(4): d.line([P(x + sx * (70 + k * 37) * s), P(y - 30 * s), P(x + sx * (70 + k * 37) * s), P(y + 30 * s)], fill=(150, 180, 255, 200), width=I(2))
    d.rectangle([P(x - 60 * s), P(y - 60 * s), P(x + 60 * s), P(y + 60 * s)], fill=(220, 180, 60, 255), outline=WHITE + (255,), width=I(3))
    d.ellipse([P(x - 30 * s), P(y - 100 * s), P(x + 30 * s), P(y - 50 * s)], fill=WHITE + (255,))
def asteroids(img, t, cx=540, cy=820, R=200, dimo=True, ang=None, period=6.0):
    put_sphere(img, cx, cy, R, t * 0.3, kind="moon", light=(-0.6, -0.4, 0.7), atmo=(150, 140, 130))
    if dimo:
        a = (t * 6.283 / period) if ang is None else ang
        x, y = cx + math.cos(a) * R * 1.8, cy + math.sin(a) * R * 0.5
        if math.sin(a) < 0: pass
        put_sphere(img, x, y, R * 0.2, t, kind="moon", light=(-0.6, -0.4, 0.7), atmo=(150, 140, 130))
        return x, y
def H_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i); stars(d, t, seed=5)
    if i == 0:
        hit = en(0) - 1.0
        x, y = asteroids(img, t, ang=0.35)
        if t < hit:
            k = clamp(t / hit); sx, sy = -100 + (x + 100) * k, 300 + (y - 300) * k
            d.line([P(sx - 120), P(sy - 60), P(sx), P(sy)], fill=(255, 200, 120, 200), width=I(8)); glow(d, sx, sy, 16, (255, 220, 150), 220)
        flash(d, x, y, t, hit, (255, 200, 120))
        text(d, (540, 320), "ÚLTIMA HORA", 84, RED, stroke=8)
        if t > hit: stamp(img, "¡BOOM!", 540, 1180, t, hit + 0.05, size=110)
    elif i == 1:
        hit = st(1) + 2.6
        put_sphere(img, 700, 820, 160, t * 0.5, kind="moon", light=(-0.6, -0.4, 0.7), atmo=(150, 140, 130))
        if t < hit:
            k = clamp((t - st(1)) / 2.6); sx = 80 + (540 - 80) * k
            hera_craft(d, sx, 820, 0.35); speedlines(d, t, 14, WHITE, dirx=1, a=120)
        flash(d, 560, 820, t, hit, (255, 200, 120))
        text(d, (540, 450), "2022", 100, YEL)
        counter(d, lambda v: f"{v:.1f} km/s", 540, 1180, t, st(1) + 3.0, 1.0, 96, YEL, 6.1)
    elif i == 2:
        put_sphere(img, 300, 1000, 200, t * 0.4)
        k = clamp(u / 2.2); ax, ay = 950 - 420 * k, 380 + 380 * k
        dv = clamp((u - 2.6) / 1.2)
        ax += 200 * dv; ay -= 260 * dv
        d.line([P(950), P(380), P(ax), P(ay)], fill=(255, 255, 255, 90), width=I(4))
        put_sphere(img, ax, ay, 50, t, kind="moon", light=(-0.6, -0.4, 0.7), atmo=(150, 140, 130))
        if u > 2.6: pill(img, 540, 400, "¿DESVIARLO?", 60, t, st(2) + 2.6, face=YEL)
    elif i == 3:
        d.ellipse([P(540 - 360), P(820 - 100), P(540 + 360), P(820 + 100)], outline=(255, 255, 255, 80), width=I(3))
        asteroids(img, t, period=3.0)
        if u > 1.0: stamp(img, "✓ FUNCIONÓ", 540, 450, t, st(3) + 0.3, size=72, face=GREEN)
        counter(d, lambda v: f"-{int(v)} MIN", 540, 1200, t, st(3) + 2.4, 1.0, 110, YEL, 33)
    elif i == 4:
        asteroids(img, t, cx=720, cy=760, R=150)
        k = eo(clamp((u - 0.3) / 3.0)); hera_craft(d, -100 + 420 * k, 1000 - 200 * k, 0.6)
        pill(img, 300, 450, "HERA · ESA", 56, t, st(4) + 0.6, face=CYAN)
        if u > 3.0: pill(img, 540, 1250, "2 AÑOS DE VIAJE", 52, t, st(4) + 3.0, face=YEL)
    elif i == 5:
        put_sphere(img, 540, 1200, 560, 0.4, kind="moon", light=(-0.5, -0.8, 0.4), atmo=(150, 140, 130))
        d.ellipse([P(420), P(720), P(660), P(800)], fill=(40, 34, 30, 230), outline=(200, 190, 180, 255), width=I(5))
        for k in range(2):
            a = t * 1.5 + k * 3.14
            hera_craft(d, 540 + math.cos(a) * 300, 480 + math.sin(a) * 80, 0.22)
        hera_craft(d, 540, 400, 0.4)
        if u > 3.6: calcard(img, 860, 1150, "FOTOS", "25 NOV", t, st(5) + 3.6, ok=False)
    elif i == 6:
        asteroids(img, t, cx=540, cy=620, R=140)
        share_plane(img, t, st(6) + 0.4, y=1020)


# =============== 5 DATOS: ANIMALES / HISTORIA / ESPACIO ===============
def fingerprint(d, x, y, r, col):
    d.ellipse([P(x - r), P(y - r * 1.25), P(x + r), P(y + r * 1.25)], fill=(250, 230, 210, 255))
    for k in range(7):
        rr = r * (0.15 + k * 0.12)
        d.arc([P(x - rr), P(y - rr * 1.2 + 10), P(x + rr), P(y + rr * 1.2 + 10)], 200 - k * 6, 520 - k * 6, fill=col + (255,), width=I(5))
def koala(d, x, y, s):
    g = (150, 150, 160)
    for sx in (-1, 1):
        d.ellipse([P(x + sx * 120 * s - 70 * s), P(y - 130 * s), P(x + sx * 120 * s + 70 * s), P(y + 10 * s)], fill=g + (255,))
        d.ellipse([P(x + sx * 120 * s - 40 * s), P(y - 100 * s), P(x + sx * 120 * s + 40 * s), P(y - 20 * s)], fill=(240, 220, 225, 255))
    d.ellipse([P(x - 130 * s), P(y - 110 * s), P(x + 130 * s), P(y + 130 * s)], fill=g + (255,))
    d.ellipse([P(x - 40 * s), P(y - 10 * s), P(x + 40 * s), P(y + 80 * s)], fill=(50, 50, 60, 255))
    for sx in (-1, 1): d.ellipse([P(x + sx * 70 * s - 14 * s), P(y - 40 * s), P(x + sx * 70 * s + 14 * s), P(y - 12 * s)], fill=INK + (255,))
def wombat(d, x, y, s):
    c = (140, 100, 70)
    d.ellipse([P(x - 190 * s), P(y - 110 * s), P(x + 150 * s), P(y + 90 * s)], fill=c + (255,))
    d.ellipse([P(x + 80 * s), P(y - 120 * s), P(x + 240 * s), P(y + 30 * s)], fill=c + (255,))
    d.ellipse([P(x + 200 * s), P(y - 60 * s), P(x + 250 * s), P(y - 20 * s)], fill=(60, 40, 30, 255))
    d.ellipse([P(x + 150 * s), P(y - 90 * s), P(x + 172 * s), P(y - 68 * s)], fill=INK + (255,))
    for lx in (-140, -60, 40, 110): d.rounded_rectangle([P(x + lx * s), P(y + 50 * s), P(x + (lx + 40) * s), P(y + 120 * s)], P(14 * s), fill=c + (255,))
def cube(d, x, y, r):
    d.polygon([(P(x - r), P(y - r * 0.5)), (P(x), P(y - r)), (P(x + r), P(y - r * 0.5)), (P(x), P(y))], fill=(150, 110, 70, 255))
    d.polygon([(P(x - r), P(y - r * 0.5)), (P(x), P(y)), (P(x), P(y + r)), (P(x - r), P(y + r * 0.5))], fill=(110, 80, 50, 255))
    d.polygon([(P(x + r), P(y - r * 0.5)), (P(x), P(y)), (P(x), P(y + r)), (P(x + r), P(y + r * 0.5))], fill=(90, 64, 40, 255))
def flamingo(d, x, y, s, col):
    d.line([P(x - 10 * s), P(y + 60 * s), P(x - 10 * s), P(y + 330 * s)], fill=col + (255,), width=I(10 * s))
    d.line([P(x + 20 * s), P(y + 60 * s), P(x + 20 * s), P(y + 200 * s), P(x + 80 * s), P(y + 180 * s)], fill=col + (255,), width=I(10 * s))
    d.ellipse([P(x - 120 * s), P(y - 40 * s), P(x + 100 * s), P(y + 90 * s)], fill=col + (255,))
    pts = [(P(x + 60 * s + 60 * s * math.sin(k / 10 * 3.6)), P(y - k * 26 * s)) for k in range(11)]
    d.line(pts, fill=col + (255,), width=I(22 * s), joint="curve")
    hx, hy = pts[-1][0] / K, pts[-1][1] / K
    d.ellipse([P(hx - 34 * s), P(hy - 30 * s), P(hx + 34 * s), P(hy + 30 * s)], fill=col + (255,))
    d.polygon([(P(hx + 20 * s), P(hy - 10 * s)), (P(hx + 90 * s), P(hy + 20 * s)), (P(hx + 30 * s), P(hy + 24 * s))], fill=(40, 40, 40, 255))
    d.ellipse([P(hx - 6 * s), P(hy - 14 * s), P(hx + 8 * s), P(hy)], fill=INK + (255,))
def dolphin(d, x, y, s, t):
    c = (90, 150, 210)
    pts = [(-260, 0), (-160, -70), (0, -90), (160, -60), (250, -10), (300, 0), (240, 20), (100, 60), (-100, 60), (-230, 30)]
    d.polygon([(P(x + px * s), P(y + py * s)) for px, py in pts], fill=c + (255,))
    d.polygon([(P(x - 20 * s), P(y - 85 * s)), (P(x + 40 * s), P(y - 170 * s)), (P(x + 70 * s), P(y - 80 * s))], fill=c + (255,))
    d.polygon([(P(x - 250 * s), P(y + 10 * s)), (P(x - 340 * s), P(y - 70 * s)), (P(x - 320 * s), P(y + 80 * s))], fill=c + (255,))
    d.ellipse([P(x + 170 * s), P(y - 40 * s), P(x + 192 * s), P(y - 18 * s)], fill=INK + (255,))
    d.chord([P(x - 200 * s), P(y - 10 * s), P(x + 240 * s), P(y + 70 * s)], 0, 180, fill=(220, 235, 250, 255))
def shark(d, x, y, s):
    c = (110, 130, 150)
    pts = [(-260, 0), (-100, -60), (100, -60), (260, 0), (100, 50), (-100, 50)]
    d.polygon([(P(x + px * s), P(y + py * s)) for px, py in pts], fill=c + (255,))
    d.polygon([(P(x - 30 * s), P(y - 58 * s)), (P(x + 20 * s), P(y - 170 * s)), (P(x + 80 * s), P(y - 58 * s))], fill=c + (255,))
    d.polygon([(P(x - 250 * s), P(y)), (P(x - 350 * s), P(y - 90 * s)), (P(x - 330 * s), P(y + 70 * s))], fill=c + (255,))
    d.ellipse([P(x + 170 * s), P(y - 30 * s), P(x + 190 * s), P(y - 10 * s)], fill=INK + (255,))
    for k in range(3): d.line([P(x + (110 - k * 22) * s), P(y - 20 * s), P(x + (100 - k * 22) * s), P(y + 20 * s)], fill=(60, 70, 90, 255), width=I(4))
def AN_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i in (0, 6): return D_scene(i, img, t, q)
    if i == 1:
        koala(d, 540, 720, 1.1)
        a = clamp((u - 2.0) / 0.4)
        if a > 0:
            fingerprint(d, 330, 1130, 90, (120, 90, 80)); fingerprint(d, 750, 1130, 90, (120, 90, 80))
            text(d, (540, 1130), "=", 110, YEL); text(d, (330, 1290), "KOALA", 40, WHITE); text(d, (750, 1290), "HUMANO", 40, WHITE)
    elif i == 2:
        wombat(d, 420, 760, 1.2)
        n = int(100 * eo(clamp((u - 2.0) / 2.2)))
        for k in range(min(n, 40)): cube(d, 160 + (k % 10) * 85, 1150 - (k // 10) * 85, 34)
        if u > 2.0: text(d, (540, 1330), f"{n} CUBOS", 76, YEL)
    elif i == 3:
        pk = clamp((u - 2.0) / 1.6)
        col = tuple(int(a + (b - a) * pk) for a, b in zip((160, 160, 165), (255, 120, 170)))
        flamingo(d, 500, 760, 1.3, col)
        for k in range(6):
            a = clamp((u - 1.4 - k * 0.15) / 0.3)
            if a > 0: d.chord([P(700 + (k % 3) * 90), P(1150 + (k // 3) * 60), P(770 + (k % 3) * 90), P(1200 + (k // 3) * 60)], 180, 360, fill=(255, 130, 110, int(255 * a)))
        pill(img, 300, 1300, "GRIS", 48, t, st(3) + 0.6, face=(170, 170, 175))
        if u > 2.2: pill(img, 760, 1330, "ROSADO", 48, t, st(3) + 2.2, face=(255, 120, 170), fg=WHITE)
    elif i == 4:
        d.rectangle([0, P(950), P(W), P(1420)], fill=(30, 90, 170, 255))
        dolphin(d, 540, 760 + 10 * math.sin(t * 2), 1.2, t)
        brain(d, 540, 1150, 0.6)
        text(d, (400, 1310), "DESPIERTO", 36, GREEN); text(d, (700, 1310), "ZZZ", 46, CYAN)
    elif i == 5:
        shark(d, 540, 640 + 10 * math.sin(t * 2), 1.1)
        a1 = clamp((u - 1.0) / 0.8); a2 = clamp((u - 2.2) / 0.8)
        d.rounded_rectangle([P(140), P(960), P(140 + 800 * a1), P(1030)], P(30), fill=CYAN + (255,))
        d.rounded_rectangle([P(140), P(1110), P(140 + 700 * a2), P(1180)], P(30), fill=GREEN + (255,))
        text(d, (150, 920), "TIBURONES: 400 M AÑOS", 40, CYAN, a=255 * min(1, a1 * 3), anchor="lm")
        text(d, (150, 1070), "ÁRBOLES: 350 M AÑOS", 40, GREEN, a=255 * min(1, a2 * 3), anchor="lm")
        if u > 3.6: stamp(img, "+50 M AÑOS", 540, 1300, t, st(5) + 3.6, size=76)

def bicorne(d, x, y, s):
    d.chord([P(x - 150 * s), P(y - 80 * s), P(x + 150 * s), P(y + 40 * s)], 180, 360, fill=(30, 30, 40, 255))
    d.ellipse([P(x - 20 * s), P(y - 70 * s), P(x + 20 * s), P(y - 30 * s)], fill=(30, 60, 200, 255), outline=(240, 40, 40, 255), width=I(5 * s))
def helmet(d, x, y, s, horns):
    if horns:
        for sx in (-1, 1):
            d.polygon([(P(x + sx * 110 * s), P(y - 40 * s)), (P(x + sx * 180 * s), P(y - 190 * s)), (P(x + sx * 140 * s), P(y - 30 * s))], fill=(240, 230, 200, 255))
    d.chord([P(x - 130 * s), P(y - 130 * s), P(x + 130 * s), P(y + 130 * s)], 180, 360, fill=(160, 160, 170, 255), outline=(90, 90, 100, 255), width=I(5))
    d.rectangle([P(x - 140 * s), P(y - 8 * s), P(x + 140 * s), P(y + 20 * s)], fill=(120, 120, 130, 255))
    d.rectangle([P(x - 12 * s), P(y), P(x + 12 * s), P(y + 90 * s)], fill=(120, 120, 130, 255))
def cross_out(d, x, y, r):
    d.line([P(x - r), P(y - r), P(x + r), P(y + r)], fill=RED + (255,), width=I(20)); d.line([P(x + r), P(y - r), P(x - r), P(y + r)], fill=RED + (255,), width=I(20))
def dentures(d, x, y, s):
    d.chord([P(x - 200 * s), P(y - 140 * s), P(x + 200 * s), P(y + 140 * s)], 180, 360, fill=(240, 130, 140, 255))
    for k in range(10):
        a = math.radians(190 + k * 16)
        tx, ty = x + math.cos(a) * 160 * s, y + math.sin(a) * 110 * s
        d.rounded_rectangle([P(tx - 18 * s), P(ty - 26 * s), P(tx + 18 * s), P(ty + 26 * s)], P(8 * s), fill=(250, 245, 225, 255))
    d.chord([P(x - 200 * s), P(y - 10 * s), P(x + 200 * s), P(y + 240 * s)], 0, 180, fill=(240, 130, 140, 255))
def HI_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i in (0, 6): return D_scene(i, img, t, q)
    if i == 1:
        figure(img, 400, 960, 1.2, col=(40, 60, 140)); bicorne(d, 400, 760, 1.0)
        for k in range(9):
            y = 1180 - k * 70
            d.line([P(620), P(y), P(660 if k % 2 else 690), P(y)], fill=WHITE + (255,), width=I(5))
        d.line([P(620), P(1180), P(620), P(620)], fill=WHITE + (255,), width=I(5))
        text(d, (800, 700), "1.70 m", 64, YEL, a=255 * clamp((u - 1.6) / 0.3))
        if u > 3.4: stamp(img, "PROPAGANDA", 540, 1330, t, st(1) + 3.4, size=70)
    elif i == 2:
        if u < 2.2:
            helmet(d, 540, 900, 1.6, True)
            if u > 1.0: cross_out(d, 540, 820, 230)
        else:
            helmet(d, 540, 900, 1.6, False); pill(img, 540, 520, "ASÍ ERAN", 60, t, st(2) + 2.2, face=GREEN)
            if u > 3.6: pill(img, 540, 1250, "CUERNOS = ÓPERA 1870", 50, t, st(2) + 3.6, face=YEL)
    elif i == 3:
        figure(img, 330, 980, 1.0, col=(90, 80, 70))
        d.ellipse([P(250), P(720), P(410), P(800)], fill=(240, 240, 240, 255))
        lay = layer(); dd = ImageDraw.Draw(lay)
        dd.rectangle([P(580), P(620), P(900), P(1040)], fill=WHITE + (255,))
        for k in range(5): dd.line([P(610), P(700 + k * 60), P(870), P(700 + k * 60)], fill=(170, 180, 200, 255), width=I(3))
        dd.text((P(740), P(860)), "A+", font=F(BLACK, 150), fill=GREEN + (255,), anchor="mm")
        place(img, lay, 740, 830, back((u - 0.8) / 0.4), 6)
        if u > 1.8: stamp(img, "MITO", 540, 1250, t, st(3) + 1.8, size=86)
    elif i == 4:
        dentures(d, 540, 820, 1.4)
        if u < 2.4:
            text(d, (540, 520), "¿MADERA?", 80, (200, 150, 90))
            if u > 1.4: cross_out(d, 540, 520, 160)
        else:
            for k, (lab, tt) in enumerate((("MARFIL", 2.4), ("METAL", 3.2), ("DIENTES HUMANOS", 4.0))):
                pill(img, 540, 1080 + k * 100, lab, 44, t, st(4) + tt, face=(YEL, CYAN, RED)[k], fg=INK if k < 2 else WHITE)
    elif i == 5:
        put_sphere(img, 330, 820, 190, t * 0.4)
        lay = layer(); dd = ImageDraw.Draw(lay)
        dd.ellipse([P(600), P(760), P(960), P(880)], fill=(60, 140, 90, 255), outline=(255, 255, 255, 200), width=I(4))
        dd.ellipse([P(640), P(780), P(920), P(860)], fill=(40, 100, 200, 255))
        place(img, lay, 780, 820, back((u - 1.0) / 0.4))
        if u > 2.0: cross_out(d, 780, 820, 150)
        if u > 3.8: stamp(img, "INVENTO DEL 1800", 540, 1250, t, st(5) + 3.8, size=66)

def footprint(d, x, y, s):
    d.ellipse([P(x - 50 * s), P(y - 120 * s), P(x + 50 * s), P(y + 40 * s)], fill=(60, 60, 70, 220))
    d.ellipse([P(x - 40 * s), P(y + 50 * s), P(x + 40 * s), P(y + 130 * s)], fill=(60, 60, 70, 220))
    for k in range(5): d.line([P(x - 40 * s), P(y - 90 * s + k * 34 * s), P(x + 40 * s), P(y - 90 * s + k * 34 * s)], fill=(30, 30, 40, 220), width=I(6 * s))
def iss(d, x, y, s):
    d.line([P(x - 200 * s), P(y), P(x + 200 * s), P(y)], fill=(200, 200, 210, 255), width=I(10 * s))
    for px in (-180, -110, 110, 180):
        d.rectangle([P(x + (px - 28) * s), P(y - 90 * s), P(x + (px + 28) * s), P(y + 90 * s)], fill=(40, 70, 160, 255), outline=(170, 190, 255, 255), width=I(2))
    d.rounded_rectangle([P(x - 60 * s), P(y - 22 * s), P(x + 60 * s), P(y + 22 * s)], P(10 * s), fill=(230, 230, 235, 255))
def ES_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i in (0, 6): return D_scene(i, img, t, q)
    if i == 1:
        put_sphere(img, 540, 1380, 520, 0.4, kind="moon", light=(-0.4, -0.9, 0.3), atmo=(200, 200, 220))
        for k in range(4):
            if u > 0.5 + k * 0.4: footprint(d, 400 + k * 90, 900 - k * 40 + (k % 2) * 30, 0.5)
        counter(d, lambda v: f"{int(v)} MILLONES", 540, 560, t, st(1) + 1.6, 1.6, 86, YEL, 100)
        text(d, (540, 650), "DE AÑOS", 50, WHITE, a=255 * clamp((u - 1.6) / 0.3))
    elif i == 2:
        sun(d, 540, 760, 220, t)
        r2 = 6
        for k in range(8): d.ellipse([P(160 + k * 108 - r2), P(1130 - r2), P(160 + k * 108 + r2), P(1130 + r2)], fill=(200, 220, 255, 255))
        counter(d, lambda v: f"{v:.1f}%", 540, 760, t, st(2) + 1.0, 1.6, 120, INK, 99.8)
        text(d, (540, 1210), "LOS PLANETAS: 0.2%", 46, CYAN, a=255 * clamp((u - 2.8) / 0.3))
    elif i == 3:
        put_sphere(img, 540, 900, 260, t * 0.4, light=(math.cos(t * 1.2), -0.2, 0.5))
        a = t * 1.6
        iss(d, 540 + math.cos(a) * 400, 900 + math.sin(a) * 140, 0.6)
        counter(d, lambda v: f"{int(v)} AMANECERES", 540, 1270, t, st(3) + 1.0, 1.8, 82, YEL, 16)
        text(d, (540, 1350), "CADA DÍA", 50, WHITE, a=255 * clamp((u - 1.0) / 0.3))
    elif i == 4:
        d.rectangle([0, P(300), P(W), P(1300)], fill=(150, 80, 50, 255))
        for k in range(10, 0, -1):
            f = k / 10; c = tuple(int(a * f + b * (1 - f)) for a, b in zip((150, 80, 50), (120, 170, 240)))
            d.ellipse([P(540 - 40 - 22 * k), P(820 - 40 - 22 * k), P(540 + 40 + 22 * k), P(820 + 40 + 22 * k)], fill=c + (255,))
        d.ellipse([P(500), P(780), P(580), P(860)], fill=(230, 240, 255, 255))
        d.polygon([(P(0), P(1300)), (P(0), P(980)), (P(300), P(900)), (P(620), P(1000)), (P(1080), P(920)), (P(1080), P(1300))], fill=(110, 50, 30, 255))
        pill(img, 540, 560, "MARTE", 70, t, st(4) + 0.3, face=(220, 90, 50), fg=WHITE)
    elif i == 5:
        glow(d, 320, 700, 70, CYAN, 220, 9); d.ellipse([P(280), P(660), P(360), P(740)], fill=(220, 240, 255, 255))
        d.ellipse([P(560), P(640), P(760), P(720)], fill=(200, 200, 210, 255)); d.line([P(740), P(680), P(960), P(620)], fill=(200, 200, 210, 255), width=I(18))
        d.ellipse([P(600), P(650), P(720), P(705)], fill=(170, 220, 255, 255))
        a = clamp((u - 2.4) / 0.5)
        if a > 0:
            for k in range(30): figure(img, 140 + (k % 10) * 90, 1080 + (k // 10) * 60, 0.16, col=((255, 90, 90), (90, 140, 255), (90, 220, 130))[k % 3])
        if u > 3.2: stamp(img, "> TODA LA HUMANIDAD", 540, 1300, t, st(5) + 3.2, size=58)


# =============== QUÉ PASARÍA SI (cuenta regresiva) ===============
def timechip(img, label, t, t0, y=440, col=RED):
    a = back((t - t0) / 0.35)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay)
    f = F(BLACK, 64); tw = d.textlength(label, font=f) / K
    d.rounded_rectangle([P(540 - tw / 2 - 70), P(y - 56), P(540 + tw / 2 + 40), P(y + 56)], P(20), fill=(10, 10, 14, 235), outline=col + (255,), width=I(5))
    blink = 255 if int(t * 2) % 2 == 0 else 90
    d.ellipse([P(540 - tw / 2 - 50), P(y - 12), P(540 - tw / 2 - 26), P(y + 12)], fill=col + (blink,))
    d.text((P(540 + 0 - 15), P(y)), label, font=f, fill=col + (255,), anchor="mm")
    place(img, lay, 540, y, a)
def thermo(d, x, y, frac, label, col):
    d.rounded_rectangle([P(x - 40), P(y - 300), P(x + 40), P(y + 140)], P(40), fill=(240, 240, 250, 255))
    d.ellipse([P(x - 75), P(y + 90), P(x + 75), P(y + 240)], fill=col + (255,))
    h = 400 * frac
    d.rounded_rectangle([P(x - 22), P(y + 130 - h), P(x + 22), P(y + 140)], P(22), fill=col + (255,))
    for k in range(9): d.line([P(x + 40), P(y - 260 + k * 45), P(x + 70), P(y - 260 + k * 45)], fill=WHITE + (200,), width=I(4))
    text(d, (x + 260, y), label, 96, col)
def snow(d, t, n=60, seed=3, a=230):
    r2 = np.random.RandomState(seed)
    for k in range(n):
        x = (r2.rand() * W + 30 * math.sin(t + k)) % W; y = 250 + (r2.rand() * 1100 + t * 90 * (0.5 + r2.rand())) % 1100
        d.ellipse([P(x - 5), P(y - 5), P(x + 5), P(y + 5)], fill=(255, 255, 255, a))
def SO_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        gone = en(0) - 2.3
        if t < gone: sun(d, 330, 760, 200, t)
        flash(d, 330, 760, t, gone, (255, 220, 120))
        put_sphere(img, 800, 1060, 110, t * 0.4, light=(-1, -0.2, 0.4) if t < gone + 1 else (-1, -0.2, 0.4))
        text(d, (540, 330), "¿QUÉ PASARÍA SI…", 82, YEL, stroke=8)
        if t > gone: stamp(img, "¡DESAPARECE!", 540, 760, t, gone + 0.05, size=80)
    elif i == 1:
        d.ellipse([P(140 - 60), P(760 - 60), P(140 + 60), P(760 + 60)], outline=(255, 220, 120, 120), width=I(4))
        put_sphere(img, 900, 760, 130, t * 0.4, light=(-1, -0.2, 0.4))
        for k in range(14):
            x = 200 + ((k * 50 + u * 80) % 650)
            glow(d, x, 760 + 30 * math.sin(k), 10, (255, 230, 140), 200, 3)
        tot = 500 * clamp(u / (en(1) - st(1)))
        timechip(img, f"{int(tot // 60):02d}:{int(tot % 60):02d}", t, st(1), y=1150, col=YEL)
    elif i == 2:
        d.rectangle([0, 0, P(W), P(H)], fill=(0, 0, 6, 200))
        stars(d, t, seed=8)
        d.ellipse([P(540 - 360), P(820 - 140), P(540 + 360), P(820 + 140)], outline=(255, 255, 255, 60), width=I(3))
        k = clamp((u - 1.2) / 3.5); ex, ey = 700 + 300 * k, 820 - 400 * k
        put_sphere(img, ex, ey, 90, t * 0.4, light=(0.1, -0.1, 0.2), night_lights=True)
        for j in range(12): d.ellipse([P(700 + 25 * j * k - 4), P(820 - 33 * j * k - 4), P(700 + 25 * j * k + 4), P(820 - 33 * j * k + 4)], fill=(255, 255, 255, 120))
        timechip(img, "MINUTO 8", t, st(2) - 0.1)
    elif i == 3:
        g = clamp(u / 3.0)
        tc = tuple(int(a + (b - a) * g) for a, b in zip((60, 170, 80), (90, 90, 80)))
        d.line([P(540), P(1250), P(540), P(900)], fill=(100, 70, 50, 255), width=I(30))
        for k, (dx, dy, r) in enumerate(((0, -120, 170), (-130, -40, 120), (130, -40, 120))):
            d.ellipse([P(540 + dx - r), P(880 + dy - r), P(540 + dx + r), P(880 + dy + r)], fill=tc + (255,))
        for k in range(6):
            yy = 1200 - ((u * 120 + k * 80) % 500)
            d.ellipse([P(180 + k * 20 - 26), P(yy - 26), P(180 + k * 20 + 26), P(yy + 26)], outline=CYAN + (200,), width=I(4))
        text(d, (200, 640), "O₂", 70, CYAN)
        if u > 2.6: pill(img, 540, 1330, "OXÍGENO: MILES DE AÑOS", 46, t, st(3) + 2.6, face=CYAN)
    elif i == 4:
        snow(d, t, 40)
        thermo(d, 300, 820, 0.55 - 0.3 * eo(clamp(u / 2)), f"{int(15 - 33 * eo(clamp(u / 2)))}°C", CYAN)
        timechip(img, "1 SEMANA", t, st(4) - 0.1)
    elif i == 5:
        snow(d, t, 90)
        d.rectangle([0, P(1150), P(W), P(1400)], fill=(200, 230, 255, 255))
        for k in range(8): d.line([P(k * 150), P(1180 + (k % 3) * 40), P(k * 150 + 120), P(1210 + (k % 2) * 50)], fill=(150, 190, 230, 255), width=I(5))
        thermo(d, 300, 760, 0.25 - 0.2 * eo(clamp(u / 2)), f"{int(-18 - 55 * eo(clamp(u / 2)))}°C", (120, 170, 255))
        timechip(img, "1 AÑO", t, st(5) - 0.1)
    elif i == 6:
        sun(d, 540, 640, 170, t)
        share_plane(img, t, st(6) + 1.6, y=1040)

def skyline(d, lights, ruin=0.0, green=0.0, base=1250):
    for k in range(8):
        bx = 70 + k * 135; bh = 260 + (k * 97) % 330
        c = (60, 70, 100) if ruin < 0.5 else (90, 80, 70)
        top = base - bh * (1 - 0.35 * ruin * ((k % 3) / 2))
        d.rectangle([P(bx - 55), P(top), P(bx + 55), P(base)], fill=c + (255,))
        for wy in range(int(top + 20), base - 20, 44):
            for wx in (-30, 10):
                on = lights * (((wy * 7 + wx + k * 13) % 5) != 0)
                d.rectangle([P(bx + wx), P(wy), P(bx + wx + 18), P(wy + 24)], fill=(255, 220, 120, int(230 * on)) if on else (30, 34, 50, 255))
        if green > 0:
            for j in range(int(6 * green)):
                gy = base - (j * 53 + k * 31) % int(bh)
                d.ellipse([P(bx - 60 + (j * 37) % 100), P(gy - 30), P(bx - 10 + (j * 37) % 100), P(gy + 30)], fill=(50, 140, 60, 255))
def HU_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        skyline(d, 1.0)
        for k in range(14):
            a = clamp(1 - (t - 1.0 - k * 0.15) / 0.4)
            x = 120 + k * 64
            if a > 0: d.ellipse([P(x - 14), P(1290), P(x + 14), P(1318)], fill=(255, 200, 160, int(255 * a)))
        text(d, (540, 330), "¿QUÉ PASARÍA SI…", 82, YEL, stroke=8)
        if t > en(0) - 2.6: stamp(img, "0 HUMANOS", 540, 620, t, en(0) - 2.6, size=80)
    elif i == 1:
        skyline(d, 1.0)
        timechip(img, "HORA 1", t, st(1) - 0.1)
    elif i == 2:
        dk = clamp((u - 0.6) / 1.5)
        skyline(d, 1 - dk)
        if dk > 0.3:
            for k in range(160):
                r2 = (k * 7919) % 1000 / 1000
                x = 100 + (k * 61) % 900; y = 500 + 300 * math.sin(x / 300) + (r2 - 0.5) * 220
                d.ellipse([P(x - 3), P(y - 3), P(x + 3), P(y + 3)], fill=(220, 210, 255, int(220 * dk * r2 + 30)))
        timechip(img, "DÍA 1", t, st(2) - 0.1)
        if u > 3.0: pill(img, 540, 1330, "VÍA LÁCTEA SOBRE NY", 46, t, st(2) + 3.0, face=(140, 120, 255), fg=WHITE)
    elif i == 3:
        d.rectangle([P(60), P(620), P(1020), P(1250)], fill=(50, 50, 56, 255))
        d.chord([P(60), P(520), P(1020), P(820)], 180, 360, fill=(50, 50, 56, 255))
        d.rectangle([P(60), P(1150), P(1020), P(1250)], fill=(90, 80, 70, 255))
        for k in range(2): d.line([P(60), P(1140 + k * 30), P(1020), P(1140 + k * 30)], fill=(160, 160, 170, 255), width=I(8))
        wl = 1250 - 520 * eo(clamp((u - 0.8) / 4.0))
        d.rectangle([P(60), P(wl), P(1020), P(1250)], fill=(40, 100, 160, 220))
        d.line([(P(x), P(wl + 8 * math.sin(x / 40 + t * 4))) for x in range(60, 1030, 20)], fill=(180, 220, 255, 255), width=I(6))
        timechip(img, "DÍA 2", t, st(3) - 0.1)
    elif i == 4:
        d.polygon([(P(330), P(1250)), (P(380), P(700)), (P(700), P(700)), (P(750), P(1250))], fill=(200, 200, 205, 255))
        for k in range(5):
            qq = (t * 0.4 + k / 5) % 1; r = 60 + 120 * qq
            d.ellipse([P(540 - r), P(640 - 400 * qq - r), P(540 + r), P(640 - 400 * qq + r)], fill=(230, 230, 230, int(150 * (1 - qq))))
        if u > 1.4:
            pul = 0.8 + 0.2 * math.sin(t * 8)
            d.polygon([(P(540), P(880)), (P(640), P(1060)), (P(440), P(1060))], fill=YEL + (int(255 * pul),), outline=INK + (255,))
            text(d, (540, 1000), "!", 90, INK, stroke=0)
        timechip(img, "AÑO 1", t, st(4) - 0.1)
    elif i == 5:
        g = eo(clamp(u / 4.0))
        skyline(d, 0, ruin=g, green=g)
        timechip(img, "+300 AÑOS", t, st(5) - 0.1, col=GREEN)
    elif i == 6:
        d.polygon([(P(80), P(1250)), (P(320), P(700)), (P(560), P(820)), (P(780), P(640)), (P(1000), P(1250))], fill=(150, 140, 130, 255))
        d.polygon([(P(320), P(700)), (P(560), P(820)), (P(780), P(640)), (P(700), P(1250)), (P(400), P(1250))], fill=(170, 160, 150, 255))
        timechip(img, "7 MILLONES DE AÑOS", t, st(6) - 0.1, col=YEL)
        share_plane(img, t, en(6) - 3.2, y=1060)

def blackhole(d, x, y, r, t):
    for k in range(10, 0, -1):
        rr = r * (1 + k * 0.25)
        d.ellipse([P(x - rr * 1.9), P(y - rr * 0.45), P(x + rr * 1.9), P(y + rr * 0.45)], outline=(255, int(120 + 12 * k), 40, 40 + k * 8), width=I(10))
    d.arc([P(x - r * 1.5), P(y - r * 1.5), P(x + r * 1.5), P(y + r * 1.5)], 180, 360, fill=(255, 190, 90, 200), width=I(14))
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(0, 0, 0, 255))
    d.chord([P(x - r * 1.9), P(y - r * 0.45 * 2), P(x + r * 1.9), P(y + r * 0.45 * 2)], 0, 180, outline=None, fill=None)
    d.arc([P(x - r * 1.9), P(y - r * 0.45), P(x + r * 1.9), P(y + r * 0.45)], 0, 180, fill=(255, 210, 120, 255), width=I(18))
def stretched(img, x, y, sy, sx, col=(255, 90, 90), tint=None):
    lay = Image.new("RGBA", (I(300), I(400)), (0, 0, 0, 0))
    figure(lay, 150, 200, 0.6, col=col, arms=0.6)
    w, h = lay.size
    lay = lay.resize((max(2, int(w * sx)), max(2, int(h * sy))), Image.BICUBIC)
    if tint:
        r_, g_, b_, a_ = lay.split(); lay = Image.merge("RGBA", (r_.point(lambda v: min(255, v + 60)), g_.point(lambda v: v // 2), b_.point(lambda v: v // 3), a_))
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))
def NE_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i); stars(d, t, seed=9)
    if i == 0:
        blackhole(d, 540, 900, 150, t)
        k = clamp(t / (en(0) + 0.2)); stretched(img, 540 + 300 * (1 - k), 560 + 260 * k, 1 + 0.6 * k, 1 - 0.3 * k)
        text(d, (540, 330), "¿QUÉ PASARÍA SI…", 82, YEL, stroke=8)
    elif i == 1:
        blackhole(d, 540, 1000, 90, t)
        pill(img, 540, 430, "AGUJERO NEGRO PEQUEÑO", 46, t, st(1) + 0.3, face=ORANGE)
        figure(img, 540, 700, 0.6)
        if u > 3.0:
            for k, (yy, w) in enumerate(((820, 18), (600, 6))):
                d.line([P(540), P(yy), P(540), P(yy + 80 * (1 + k))], fill=(RED if k == 0 else CYAN) + (255,), width=I(w + 6))
            text(d, (700, 860), "PIES: MÁS", 40, RED, anchor="lm"); text(d, (700, 600), "CABEZA: MENOS", 40, CYAN, anchor="lm")
    elif i == 2:
        blackhole(d, 540, 1100, 90, t)
        k = eo(clamp((u - 0.3) / 2.0))
        stretched(img, 540, 760 + 120 * k, 1 + 2.6 * k, 1 - 0.75 * k)
        if u > 2.4: stamp(img, "ESPAGUETIZACIÓN", 540, 450, t, st(2) + 2.4, size=62)
    elif i == 3:
        blackhole(d, 540, 900, 260, t)
        k = clamp(u / (en(3) - st(3)))
        figure(img, 540, 450 + 380 * k, 0.4)
        pill(img, 540, 1330, "MILLONES DE SOLES", 50, t, st(3) + 0.6, face=YEL)
        if u > 3.0: pill(img, 820, 450, "NADA ESPECIAL", 40, t, st(3) + 3.0, face=GREEN)
    elif i == 4:
        blackhole(d, 540, 1000, 200, t)
        k = 1 - math.exp(-u * 0.6)
        stretched(img, 540, 560 + 230 * k, 1, 1, tint=k > 0.5)
        figure(img, 160, 520, 0.35, col=(90, 140, 255))
        d.line([P(200), P(520), P(480), P(560 + 230 * k)], fill=(255, 255, 255, 60), width=I(3))
        if u > en(4) - st(4) - 1.8: stamp(img, "¡CONGELADO!", 540, 420, t, en(4) - 1.8, size=70, face=(40, 120, 230))
    elif i == 5:
        d.rectangle([0, 0, P(W), P(H)], fill=(0, 0, 0, 160))
        glow(d, 540, 820, 150, (255, 160, 60), 160)
        cd = max(0.0, 12.8 - 12.8 * clamp((u - 2.6) / 3.0))
        timechip(img, f"00:{cd:04.1f}", t, st(5) + 2.6, y=820, col=RED)
        pill(img, 540, 450, "SIMULACIÓN NASA", 48, t, st(5) + 1.6, face=CYAN)
    elif i == 6:
        for k, (lab, col) in enumerate((("SÍ", GREEN), ("NO", RED))):
            a = back((u - 0.3 - k * 0.3) / 0.35)
            if a <= 0.01: continue
            x = 330 + k * 420; lay = layer(); dd = ImageDraw.Draw(lay)
            dd.rounded_rectangle([P(x - 150), P(480), P(x + 150), P(680)], P(50), fill=col + (255,))
            dd.text((P(x), P(580)), lab, font=F(BLACK, 110), fill=WHITE + (255,), anchor="mm")
            place(img, lay, x, 580, a)
        blackhole(d, 540, 880, 80, t)
        share_plane(img, t, st(6) + 2.0, y=1080)


# =============== SUPONGAMOS QUE (serie tú) ===============
def depth_gauge(img, v, vmax, unit="m", col=YEL, x=960, y0=420, y1=1300):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([P(x - 14), P(y0), P(x + 14), P(y1)], P(14), fill=(255, 255, 255, 60))
    f = clamp(v / vmax); yy = y0 + (y1 - y0) * f
    d.rounded_rectangle([P(x - 14), P(y0), P(x + 14), P(yy)], P(14), fill=col + (255,))
    d.polygon([(P(x - 24), P(yy)), (P(x - 60), P(yy - 22)), (P(x - 60), P(yy + 22))], fill=col + (255,))
    text(d, (x - 74, yy), f"{int(v):,} {unit}", 40, col, anchor="rm")
def layers_bg(d, ground=600, depth_frac=1.0):
    d.rectangle([0, P(300), P(W), P(ground)], fill=(120, 180, 240, 255))
    cols = [(110, 80, 50), (130, 90, 60), (150, 100, 70), (170, 90, 60), (190, 80, 50), (210, 70, 40)]
    h = (1400 - ground) / len(cols)
    for k, c in enumerate(cols):
        d.rectangle([0, P(ground + k * h), P(W), P(ground + (k + 1) * h)], fill=c + (255,))
    d.rectangle([0, P(ground - 14), P(W), P(ground + 6)], fill=(70, 160, 70, 255))
def shovel(d, x, y, a=0):
    d.line([P(x), P(y), P(x + 70 * math.cos(a)), P(y + 70 * math.sin(a) + 90)], fill=(130, 90, 50, 255), width=I(10))
    d.polygon([(P(x + 50), P(y + 150)), (P(x + 100), P(y + 150)), (P(x + 75), P(y + 200))], fill=(180, 180, 190, 255))
def CA_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        layers_bg(d)
        hd = 40 + 120 * clamp(t / 4)
        d.rectangle([P(520), P(600), P(600), P(600 + hd)], fill=(30, 20, 14, 255))
        figure(img, 400, 470 + 8 * abs(math.sin(t * 6)), 0.7, arms=0.5 + 0.5 * abs(math.sin(t * 6)))
        shovel(d, 470, 440 + 20 * abs(math.sin(t * 6)))
        text(d, (540, 360), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
    elif i == 1:
        layers_bg(d)
        dep = eo(clamp(u / (en(1) - st(1))))
        d.rectangle([P(520), P(600), P(600), P(600 + 700 * dep)], fill=(30, 20, 14, 255))
        figure(img, 560, 600 + 700 * dep - 60, 0.3)
        depth_gauge(img, 2000 * dep, 12262)
        thermo(d, 180, 900, 0.3 + 0.4 * dep, "", (255, 120 - int(60 * dep), 60))
    elif i == 2:
        layers_bg(d, ground=420)
        k = eo(clamp((u - 0.3) / 3.0))
        d.line([P(560), P(420), P(560), P(420 + 900 * k)], fill=(20, 12, 8, 255), width=I(10))
        depth_gauge(img, 12262 * k, 12262, col=RED)
        if u > 1.0: pill(img, 300, 520, "POZO DE KOLA · RUSIA", 40, t, st(2) + 1.0, face=YEL)
        if u > 3.4: stamp(img, "12,262 m", 400, 1000, t, st(2) + 3.4, size=84)
    elif i == 3:
        counter(d, lambda v: f"{int(v)} AÑOS", 540, 560, t, st(3) + 0.3, 1.8, 120, YEL, 19)
        lay = layer(); dd = ImageDraw.Draw(lay)
        dd.ellipse([P(340), P(860), P(740), P(1060)], fill=(110, 80, 50, 255), outline=(200, 170, 120, 255), width=I(8))
        dd.ellipse([P(470), P(930), P(610), P(990)], fill=(10, 6, 4, 255))
        dd.line([P(470), P(1100), P(610), P(1100)], fill=WHITE + (255,), width=I(6))
        dd.text((P(540), P(1150)), "23 cm", font=F(BLACK, 60), fill=YEL + (255,), anchor="mm")
        place(img, lay, 540, 980, back((u - 2.0) / 0.4))
    elif i == 4:
        a1 = clamp((u - 0.3) / 0.3); a2 = clamp((u - 1.8) / 0.3)
        thermo(d, 250, 860, 0.45, "", (255, 170, 60))
        text(d, (250, 1180), "ESPERADO: 100°", 40, (255, 170, 60), a=255 * a1)
        thermo(d, 720, 860, 0.45 + 0.45 * eo(a2), "", RED)
        text(d, (720, 1180), "REAL: 180°", 46, RED, a=255 * a2)
        if u > 3.6: stamp(img, "¡PARARON!", 540, 520, t, st(4) + 3.6, size=90)
    elif i == 5:
        cross_section(img, t)
        d.polygon([(P(540), P(EC[1] - ER - 30)), (P(510), P(EC[1] - ER - 80)), (P(570), P(EC[1] - ER - 80))], fill=YEL + (255,))
        counter(d, lambda v: f"{v:.1f}%", 540, 420, t, st(5) + 2.4, 1.2, 130, YEL, 0.2)
    elif i == 6:
        layers_bg(d)
        d.rectangle([P(520), P(600), P(600), P(1400)], fill=(30, 20, 14, 255))
        share_plane(img, t, st(6) + 0.6, y=900)
        if t > en(6) - 1.4: text(d, (540, 1300), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def ocean_bg(d, dark):
    for k in range(20):
        y = 300 + k * 55
        f = min(1, k / 19 * 0.6 + dark)
        c = tuple(int(a * (1 - f) + b * f) for a, b in zip((40, 140, 220), (2, 6, 20)))
        d.rectangle([0, P(y), P(W), P(y + 56)], fill=c + (255,))
def fish(d, x, y, s, t, glow_=False):
    d.ellipse([P(x - 70 * s), P(y - 40 * s), P(x + 70 * s), P(y + 40 * s)], fill=(40, 40, 60, 255))
    d.polygon([(P(x - 60 * s), P(y)), (P(x - 120 * s), P(y - 40 * s)), (P(x - 120 * s), P(y + 40 * s))], fill=(40, 40, 60, 255))
    d.ellipse([P(x + 30 * s), P(y - 20 * s), P(x + 46 * s), P(y - 4 * s)], fill=WHITE + (255,))
    for k in range(5): d.polygon([(P(x + (40 + k * 6) * s), P(y + 10 * s)), (P(x + (44 + k * 6) * s), P(y + 24 * s)), (P(x + (48 + k * 6) * s), P(y + 10 * s))], fill=WHITE + (255,))
    if glow_:
        d.line([P(x + 40 * s), P(y - 36 * s), P(x + 90 * s), P(y - 110 * s), P(x + 130 * s), P(y - 90 * s)], fill=(80, 80, 100, 255), width=I(4))
        glow(d, x + 130 * s, y - 90 * s, 16 * s * (1 + 0.2 * math.sin(t * 5)), (120, 255, 220), 230, 5)
def MA_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        ocean_bg(d, 0)
        d.rectangle([0, P(300), P(W), P(620)], fill=(120, 190, 250, 255))
        d.line([(P(x), P(620 + 14 * math.sin(x / 50 + t * 3))) for x in range(0, 1100, 20)], fill=WHITE + (255,), width=I(10))
        k = clamp((t - 1.0) / 2.0)
        figure(img, 540, 520 + 480 * k * k, 0.65, rot=180 * k)
        text(d, (540, 360), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
    elif i == 1:
        k = eo(clamp(u / (en(1) - st(1))))
        ocean_bg(d, 0.4 * k)
        figure(img, 460, 760 + 60 * math.sin(t), 0.6, rot=180)
        depth_gauge(img, 10935 * k, 10935, col=CYAN)
        if u > 1.2: pill(img, 400, 450, "ABISMO CHALLENGER", 44, t, st(1) + 1.2, face=CYAN)
    elif i == 2:
        ocean_bg(d, 0.6)
        d.polygon([(P(60), P(1400)), (P(60), P(560)), (P(180), P(560)), (P(380), P(1300)), (P(700), P(1300)), (P(900), P(560)), (P(1020), P(560)), (P(1020), P(1400))], fill=(40, 30, 30, 255))
        k = eo(clamp((u - 0.5) / 1.5))
        d.polygon([(P(380), P(1300)), (P(540), P(1300 - 520 * k)), (P(700), P(1300))], fill=(170, 160, 150, 255))
        d.polygon([(P(510), P(1300 - 470 * k)), (P(540), P(1300 - 520 * k)), (P(570), P(1300 - 470 * k))], fill=WHITE + (255,))
        if u > 2.2:
            d.line([P(780), P(560), P(780), P(780)], fill=YEL + (255,), width=I(6))
            text(d, (800, 670), "+2 KM", 56, YEL, anchor="lm")
        text(d, (540, 1340), "EVEREST", 50, WHITE, a=255 * k)
    elif i == 3:
        dk = clamp(u / 2.0)
        ocean_bg(d, 0.6 + 0.4 * dk)
        for k in range(10):
            yy = 1300 - ((u * 140 + k * 100) % 900)
            d.ellipse([P(300 + (k * 53) % 500 - 10), P(yy - 10), P(300 + (k * 53) % 500 + 10), P(yy + 10)], outline=(180, 220, 255, 150), width=I(3))
        figure(img, 540, 800, 0.4)
        d.rectangle([0, P(300), P(W), P(1400)], fill=(0, 0, 8, int(150 * dk)))
        thermo(d, 200, 880, 0.12, "", CYAN)
        text(d, (620, 1200), "1 – 4 °C", 80, CYAN, a=255 * clamp((u - 2.4) / 0.3))
    elif i == 4:
        ocean_bg(d, 1)
        sq = 1 - 0.25 * eo(clamp((u - 1.0) / 2.0))
        lay = Image.new("RGBA", (I(400), I(560)), (0, 0, 0, 0)); figure(lay, 200, 280, 0.9)
        lay = lay.resize((int(lay.width * sq), int(lay.height * sq)), Image.BICUBIC)
        img.alpha_composite(lay, (int(P(540) - lay.width / 2), int(P(820) - lay.height / 2)))
        for k in range(8):
            an = k / 8 * 6.283; r0 = 330 - 40 * math.sin(t * 6); r1 = 220
            d.line([P(540 + math.cos(an) * r0), P(820 + math.sin(an) * r0), P(540 + math.cos(an) * r1), P(820 + math.sin(an) * r1)], fill=RED + (230,), width=I(14))
        counter(d, lambda v: f"×{int(v):,}", 540, 440, t, st(4) + 0.6, 1.4, 120, YEL, 1000)
        if u > 3.2: pill(img, 540, 1250, "8 TONELADAS / PULGADA²", 48, t, st(4) + 3.2, face=RED, fg=WHITE)
    elif i == 5:
        ocean_bg(d, 1)
        k = eo(clamp((u - 1.4) / 1.6)); sc = 1 - 0.92 * k
        x, y = 540, 820
        d.rounded_rectangle([P(x - 90 * sc), P(y - 180 * sc), P(x + 90 * sc), P(y + 200 * sc)], P(40 * sc), fill=(200, 230, 255, 160), outline=WHITE + (255,), width=I(max(2, 6 * sc)))
        d.rectangle([P(x - 30 * sc), P(y - 260 * sc), P(x + 30 * sc), P(y - 180 * sc)], fill=(60, 140, 255, 255))
        if k > 0.9:
            d.ellipse([P(x - 22), P(y - 22), P(x + 22), P(y + 22)], fill=(110, 200, 90, 255))
            text(d, (540, 1050), "= GUISANTE", 70, GREEN)
        text(d, (540, 430), "1 LITRO DE AIRE", 60, WHITE)
    elif i == 6:
        ocean_bg(d, 1)
        fish(d, 520 + 30 * math.sin(t), 720, 1.6, t, glow_=True)
        share_plane(img, t, st(6) + 2.4, y=1000)
        if t > en(6) - 1.4: text(d, (540, 1300), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def lungs(d, x, y, s, inflate):
    for sx in (-1, 1):
        w = (110 + 50 * inflate) * s
        d.ellipse([P(x + sx * 90 * s - w), P(y - 180 * s), P(x + sx * 90 * s + w), P(y + 180 * s)], fill=(250, 130, 150, 255), outline=WHITE + (255,), width=I(4))
    d.line([P(x), P(y - 280 * s), P(x), P(y - 100 * s)], fill=(240, 200, 210, 255), width=I(24 * s))
def SI_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i); stars(d, t, seed=12)
    if i == 0:
        put_sphere(img, 540, 1500, 600, t * 0.05)
        iss(d, 760, 600, 1.0)
        k = clamp((t - 1.0) / 3.0)
        figure(img, 680 - 260 * k, 720 + 160 * k, 0.6, rot=60 * t, arms=1, legs=1)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.4: stamp(img, "¿CUÁNTO DURAS?", 540, 1180, t, en(0) - 1.4, size=64)
    elif i == 1:
        for k in range(12):
            an = k / 12 * 6.283
            d.polygon([(P(540), P(800)), (P(540 + math.cos(an) * 260), P(800 + math.sin(an) * 260)), (P(540 + math.cos(an + 0.25) * 140), P(800 + math.sin(an + 0.25) * 140))], fill=(255, 160, 60, 220))
        figure(img, 540, 800, 0.5)
        if u > 1.2: cross_out(d, 540, 800, 260)
        if u > 1.6: stamp(img, "MITO DE PELÍCULA", 540, 1250, t, st(1) + 1.6, size=62)
    elif i == 2:
        inf = 0.5 + 0.5 * math.sin(u * 2) if u < 2.6 else max(0, 1 - (u - 2.6))
        lungs(d, 540, 820, 1.2, inf)
        for k in range(5):
            yy = 560 - ((u * 200 + k * 60) % 300)
            d.ellipse([P(540 - 12), P(yy - 12), P(540 + 12), P(yy + 12)], fill=(200, 230, 255, 200))
        pill(img, 540, 1250, "SUELTA EL AIRE", 60, t, st(2) + 0.4, face=CYAN)
    elif i == 3:
        figure(img, 540, 820, 1.0)
        for k in range(8):
            yy = 690 - ((u * 120 + k * 30) % 200)
            d.ellipse([P(540 + (k % 3 - 1) * 20 - 9), P(yy - 9), P(540 + (k % 3 - 1) * 20 + 9), P(yy + 9)], outline=CYAN + (230,), width=I(3))
        if u > 2.6: pill(img, 540, 1250, "NASA · AÑOS 60", 54, t, st(3) + 2.6, face=YEL)
    elif i == 4:
        cd = max(0.0, 15 - 15 * clamp(u / 2.6))
        figure(img, 540, 900, 0.8, rot=20 * clamp((u - 2.6) / 0.6))
        d.rectangle([0, 0, P(W), P(H)], fill=(0, 0, 0, int(200 * clamp((u - 2.2) / 1.0))))
        timechip(img, f"00:{cd:04.1f}", t, st(4), y=470)
        if u > 3.0: stamp(img, "DESMAYO", 540, 1250, t, st(4) + 3.0, size=86)
    elif i == 5:
        sec = 120 * clamp(u / (en(5) - st(5)))
        col = GREEN if sec < 90 else RED
        timechip(img, f"{int(sec // 60)}:{int(sec % 60):02d}", t, st(5), y=600, col=col)
        d.rounded_rectangle([P(140), P(820), P(940), P(890)], P(35), fill=(255, 255, 255, 50))
        d.rounded_rectangle([P(140), P(820), P(140 + 800 * min(1, sec / 120)), P(890)], P(35), fill=col + (255,))
        d.line([P(740), P(800), P(740), P(910)], fill=WHITE + (255,), width=I(6))
        text(d, (740, 960), "90 s", 44, WHITE)
        text(d, (540, 1150), "SOBREVIVES" if sec < 90 else "YA NO", 90, col)
    elif i == 6:
        put_sphere(img, 540, 1500, 600, t * 0.05)
        share_plane(img, t, st(6) + 1.4, y=820)
        if t > en(6) - 1.4: text(d, (540, 1150), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))


# =============== SUPONGAMOS 3: RAYO / AVIÓN / JÚPITER ===============
def bolt(d, x0, y0, x1, y1, t, seed=1, w=12):
    r2 = np.random.RandomState(seed + int(t * 20))
    pts = [(x0, y0)]
    for k in range(1, 10):
        f = k / 10
        pts.append((x0 + (x1 - x0) * f + r2.randint(-60, 60), y0 + (y1 - y0) * f))
    pts.append((x1, y1))
    PP = [(P(a), P(b)) for a, b in pts]
    d.line(PP, fill=(150, 180, 255, 120), width=I(w * 3)); d.line(PP, fill=(255, 255, 255, 255), width=I(w))
def clouds(d, t, y=420, col=(60, 60, 80)):
    for k in range(7):
        x = (k * 180 + t * 20) % 1300 - 110
        d.ellipse([P(x - 150), P(y - 80 + (k % 2) * 30), P(x + 150), P(y + 80 + (k % 2) * 30)], fill=col + (255,))
def fern(d, x, y, a, l, depth):
    if depth == 0 or l < 6: return
    x2, y2 = x + math.cos(a) * l, y + math.sin(a) * l
    d.line([P(x), P(y), P(x2), P(y2)], fill=(200, 60, 70, 230), width=I(max(2, depth * 1.6)))
    fern(d, x2, y2, a - 0.45, l * 0.72, depth - 1); fern(d, x2, y2, a + 0.45, l * 0.72, depth - 1)
def RA_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        clouds(d, t); figure(img, 540, 1040, 1.1)
        hit = en(0) - 0.9
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if hit <= t < hit + 0.4:
            bolt(d, 540, 460, 540, 940, t, w=16); d.rectangle([0, 0, P(W), P(H)], fill=(255, 255, 255, int(200 * (1 - (t - hit) / 0.4))))
        if t > hit: stamp(img, "¿SOBREVIVES?", 540, 1300, t, hit + 0.1, size=70)
    elif i == 1:
        clouds(d, t)
        if int(t * 8) % 3: bolt(d, 540, 460, 540, 940, t, w=14)
        figure(img, 540, 1040, 1.1); glow(d, 540, 1000, 160, (150, 180, 255), 120)
        counter(d, lambda v: f"{int(v):,} V", 540, 1300, t, st(1) + 0.6, 1.8, 90, YEL, 300000000)
    elif i == 2:
        counter(d, lambda v: f"{int(v):,}°C", 540, 560, t, st(2) + 0.3, 1.6, 120, (180, 200, 255), 30000)
        bolt(d, 300, 700, 340, 1200, t, w=12)
        sun(d, 780, 960, 120, t)
        text(d, (780, 1180), "SOL: ~5,500°C", 40, YEL, a=255 * clamp((u - 2.0) / 0.3))
        if u > 3.4: stamp(img, "×5", 540, 1300, t, st(2) + 3.4, size=110)
    elif i == 3:
        figure(img, 540, 900, 1.0, arms=1)
        k = clamp((u - 0.8) / 1.5)
        for j, (dx, dy, c) in enumerate(((-300, -240, (60, 120, 220)), (320, -200, (220, 80, 80)), (-260, 260, (240, 240, 240)), (300, 280, (240, 240, 240)))):
            x, y = 540 + dx * k, 900 + dy * k
            d.rounded_rectangle([P(x - 40), P(y - 25), P(x + 40), P(y + 25)], P(10), fill=c + (255,))
        if u > 2.4: stamp(img, "¡SIN MEDIAS!", 540, 420, t, st(3) + 2.4, size=74)
    elif i == 4:
        d.rounded_rectangle([P(160), P(460), P(920), P(1260)], P(80), fill=SKIN + (255,))
        g = clamp((u - 0.6) / 2.4)
        if g > 0: fern(d, 540, 1220, -math.pi / 2, 230 * g, int(2 + 7 * g))
        if u > 3.2: pill(img, 540, 1350, "FIGURAS DE LICHTENBERG", 44, t, st(4) + 3.2, face=YEL)
    elif i == 5:
        for k in range(10):
            a = clamp((u - 0.4 - k * 0.1) / 0.3)
            if a <= 0: continue
            x = 160 + (k % 5) * 190; y = 640 + (k // 5) * 300
            col = RED if (k == 9 and u > 2.6) else (GREEN if u > 2.6 else (200, 200, 210))
            d.ellipse([P(x - 34), P(y - 110), P(x + 34), P(y - 42)], fill=col + (255,)); d.rounded_rectangle([P(x - 50), P(y - 40), P(x + 50), P(y + 80)], P(30), fill=col + (255,))
        counter(d, lambda v: f"{int(v)}%", 540, 1300, t, st(5) + 2.6, 1.0, 130, GREEN, 90)
    elif i == 6:
        clouds(d, t); house(d, 540, 900, 2.6)
        share_plane(img, t, st(6) + 1.6, y=1080)
        if t > en(6) - 1.4: text(d, (540, 1360), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def cabin(d, t, hole=0.0):
    d.rectangle([0, P(380), P(W), P(1400)], fill=(225, 225, 230, 255))
    d.rectangle([0, P(1200), P(W), P(1400)], fill=(80, 90, 110, 255))
    for k in range(4):
        x = 140 + k * 260
        d.rounded_rectangle([P(x - 50), P(560), P(x + 50), P(720)], P(40), fill=(150, 190, 240, 255), outline=(170, 170, 180, 255), width=I(10))
        d.rounded_rectangle([P(x - 90), P(900), P(x + 90), P(1210)], P(30), fill=(40, 70, 140, 255))
    if hole > 0:
        r = 90 * hole
        d.polygon([(P(660 + r * math.cos(a) * (0.7 + 0.3 * math.sin(a * 5))), P(640 + r * math.sin(a) * (0.7 + 0.3 * math.sin(a * 5)))) for a in np.linspace(0, 6.28, 24)], fill=(10, 20, 50, 255))
def mask(d, x, y, drop):
    yy = 380 + (y - 380) * drop
    d.line([P(x), P(380), P(x), P(yy - 40)], fill=(200, 200, 200, 255), width=I(4))
    d.chord([P(x - 40), P(yy - 50), P(x + 40), P(yy + 30)], 0, 180, fill=(250, 210, 40, 255))
    d.rectangle([P(x - 40), P(yy - 14), P(x + 40), P(yy - 6)], fill=(250, 210, 40, 255))
def plane(d, x, y, s, rot=0):
    a = math.radians(rot); c, si = math.cos(a), math.sin(a)
    def Q(px, py): return (P(x + (px * c - py * si) * s), P(y + (px * si + py * c) * s))
    d.polygon([Q(-200, -20), Q(180, -20), Q(220, 0), Q(180, 20), Q(-200, 20)], fill=(240, 240, 245, 255))
    d.polygon([Q(-20, 0), Q(60, 0), Q(-60, 140), Q(-100, 140)], fill=(200, 200, 210, 255))
    d.polygon([Q(-20, 0), Q(60, 0), Q(-60, -140), Q(-100, -140)], fill=(200, 200, 210, 255))
    d.polygon([Q(-200, -20), Q(-160, -20), Q(-200, -90)], fill=(60, 120, 220, 255))
def AV_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        hole = clamp((t - (en(0) - 1.6)) / 0.3)
        cabin(d, t, hole)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if hole > 0: speedlines(d, t, 14, WHITE, dirx=1, a=150); stamp(img, "¡DESPRESURIZACIÓN!", 540, 860, t, en(0) - 1.5, size=56)
    elif i == 1:
        cabin(d, t, 1); speedlines(d, t, 16, WHITE, dirx=1, a=150)
        for k in range(4): mask(d, 140 + k * 260, 820, eo(clamp((u - 1.4 - k * 0.1) / 0.5)))
    elif i == 2:
        cd = max(15.0, 30 - 15 * clamp(u / 4.0))
        timechip(img, f"00:{cd:04.1f}", t, st(2), y=560)
        text(d, (540, 760), "10,000 m", 100, CYAN)
        figure(img, 540, 1080, 0.6)
        if u > 3.0: stamp(img, "15 – 30 SEGUNDOS", 540, 1330, t, st(2) + 3.0, size=64)
    elif i == 3:
        figure(img, 400, 900, 0.9); mask(d, 400, 795, 1)
        figure(img, 720, 990, 0.55, col=(90, 200, 140))
        if u > 1.6: mask(d, 720, 925, eo(clamp((u - 3.0) / 0.5)))
        pill(img, 540, 450, "1. TU MASCARILLA", 54, t, st(3) + 0.5, face=YEL)
        if u > 2.6: pill(img, 540, 1300, "2. AYUDA A LOS DEMÁS", 50, t, st(3) + 2.6, face=GREEN)
    elif i == 4:
        k = eo(clamp(u / 3.0))
        plane(d, 300 + 400 * k, 520 + 560 * k, 1.0, rot=25)
        depth_gauge(img, 10000 - 6500 * k, 10000, unit="m", col=CYAN)
    elif i == 5:
        timechip(img, "10,000 m → SEGUNDOS", t, st(5), y=560, col=RED)
        if u > 1.8: timechip(img, "5,500 m → MINUTOS", t, st(5) + 1.8, y=820, col=GREEN)
        if u > 3.0: stamp(img, "¡RESPIRA!", 540, 1150, t, st(5) + 3.0, size=86, face=GREEN)
    elif i == 6:
        plane(d, 540 + 60 * math.sin(t), 700, 1.4)
        share_plane(img, t, st(6) + 1.6, y=1040)
        if t > en(6) - 1.4: text(d, (540, 1340), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def capsule(d, x, y, s, heat=0.0):
    if heat > 0:
        for k, c in enumerate(((255, 120, 30), (255, 170, 60), (255, 220, 120))):
            r = (110 - k * 25) * s * (0.7 + 0.3 * heat)
            d.ellipse([P(x - r), P(y + 50 * s - r * 0.6), P(x + r), P(y + 50 * s + r * 0.9)], fill=c + (255,))
    d.polygon([(P(x - 70 * s), P(y + 40 * s)), (P(x + 70 * s), P(y + 40 * s)), (P(x + 30 * s), P(y - 60 * s)), (P(x - 30 * s), P(y - 60 * s))], fill=(200, 200, 210, 255))
    d.chord([P(x - 80 * s), P(y + 10 * s), P(x + 80 * s), P(y + 80 * s)], 0, 180, fill=(120, 80, 50, 255))
def bands_bg(d, t, dark=0.0):
    for k in range(22):
        y = 300 + k * 52
        b = math.sin(k * 0.9 + t * 0.3)
        c = (int(200 + 40 * b), int(150 + 40 * b), int(100 + 30 * b))
        c = tuple(int(v * (1 - dark)) for v in c)
        d.rectangle([0, P(y), P(W), P(y + 54)], fill=c + (255,))
        x = (t * 160 * (1 if k % 2 else -1) + k * 97) % 1300 - 100
        d.ellipse([P(x - 120), P(y + 6), P(x + 120), P(y + 46)], fill=tuple(min(255, int(v * 1.1)) for v in c) + (255,))
def JU_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        put_sphere(img, 540, 1050, 420, t * 0.25, kind="jupiter", atmo=(255, 200, 140), light=(-0.5, -0.3, 0.8))
        k = clamp(t / 4); capsule(d, 900 - 300 * k, 420 + 200 * k, 0.6)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.4: stamp(img, "¿DÓNDE ATERRIZO?", 540, 560, t, en(0) - 1.4, size=60)
    elif i == 1:
        bands_bg(d, t)
        capsule(d, 540, 760 + 40 * math.sin(t * 2), 1.0)
        pill(img, 540, 1250, "HIDRÓGENO + HELIO", 54, t, st(1) + 1.6, face=WHITE)
        if u > 0.6: stamp(img, "SIN SUELO", 540, 450, t, st(1) + 0.6, size=76)
    elif i == 2:
        bands_bg(d, t * 3)
        speedlines(d, t, 22, WHITE, dirx=1, a=170)
        capsule(d, 540, 760, 1.0, heat=0.8)
        counter(d, lambda v: f"{int(v):,} km/h", 540, 450, t, st(2) + 0.3, 1.4, 90, YEL, 170000)
        if u > 3.4: pill(img, 540, 1250, "VIENTOS: +600 km/h", 54, t, st(2) + 3.4, face=RED, fg=WHITE)
    elif i == 3:
        dk = clamp(u / 3)
        bands_bg(d, t, dark=0.85 * dk)
        capsule(d, 540, 760, 1.0, heat=0.4 + 0.4 * dk)
        depth_gauge(img, 100 * dk, 100, unit="atm", col=ORANGE)
    elif i == 4:
        bands_bg(d, t, dark=0.9)
        dead = st(4) + 4.0
        if t < dead: capsule(d, 540, 760, 0.9, heat=0.9)
        flash(d, 540, 760, t, dead, (255, 160, 60))
        mins = 58 * clamp((u - 1.6) / 2.4)
        timechip(img, f"{int(mins):02d} MIN", t, st(4) + 1.4, y=1180)
        text(d, (540, 440), "GALILEO · 1995", 70, CYAN)
    elif i == 5:
        glow(d, 540, 820, 220, (255, 200, 120), 200, 8)
        d.ellipse([P(440), P(720), P(640), P(920)], fill=(255, 230, 180, 255))
        counter(d, lambda v: f"×{int(v):,}", 540, 1200, t, st(5) + 1.0, 2.0, 100, YEL, 100000000)
    elif i == 6:
        put_sphere(img, 540, 760, 300, t * 0.25, kind="jupiter", atmo=(255, 200, 140), light=(-0.5, -0.3, 0.8))
        share_plane(img, t, st(6) + 1.6, y=1120)
        if t > en(6) - 1.4: text(d, (540, 1360), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))


# =============== SUPONGAMOS 4: ELEVADOR / ARENAS / EVEREST ===============
def shaft(d, cx=540, y0=320, y1=1400):
    d.rectangle([P(cx - 230), P(y0), P(cx + 230), P(y1)], fill=(40, 40, 50, 255))
    for sx in (-1, 1): d.rectangle([P(cx + sx * 215 - 8), P(y0), P(cx + sx * 215 + 8), P(y1)], fill=(150, 150, 160, 255))
def ecar(d, cx, cy, ncables=6, cut=0, top=320, brakes=False):
    for k in range(ncables):
        x = cx - 60 + k * 120 / max(1, ncables - 1)
        if k < cut: d.line([P(x), P(top), P(x + 10), P(top + 120)], fill=(170, 170, 180, 255), width=I(5))
        else: d.line([P(x), P(top), P(x), P(cy - 160)], fill=(190, 190, 200, 255), width=I(6))
    d.rectangle([P(cx - 180), P(cy - 160), P(cx + 180), P(cy + 160)], fill=(200, 170, 110, 255), outline=(120, 90, 50, 255), width=I(8))
    d.rectangle([P(cx - 4), P(cy - 150), P(cx + 4), P(cy + 150)], fill=(120, 90, 50, 255))
    if brakes:
        for sx in (-1, 1): d.polygon([(P(cx + sx * 180), P(cy + 100)), (P(cx + sx * 212), P(cy + 70)), (P(cx + sx * 212), P(cy + 160))], fill=RED + (255,))
def skyscraper(d, x, base, s=1.0):
    d.rectangle([P(x - 90 * s), P(base - 700 * s), P(x + 90 * s), P(base)], fill=(150, 150, 170, 255))
    d.rectangle([P(x - 60 * s), P(base - 820 * s), P(x + 60 * s), P(base - 700 * s)], fill=(150, 150, 170, 255))
    d.rectangle([P(x - 30 * s), P(base - 900 * s), P(x + 30 * s), P(base - 820 * s)], fill=(150, 150, 170, 255))
    d.line([P(x), P(base - 900 * s), P(x), P(base - 1000 * s)], fill=(150, 150, 170, 255), width=I(8))
    for k in range(18):
        for j in range(3): d.rectangle([P(x - 70 * s + j * 50 * s), P(base - 680 * s + k * 36 * s), P(x - 50 * s + j * 50 * s), P(base - 660 * s + k * 36 * s)], fill=(255, 230, 140, 200))
def EL_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        shaft(d); ecar(d, 540, 820, cut=6 if t > en(0) - 1.6 else 0)
        figure(img, 540, 850, 0.6)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.6: stamp(img, "¡SE ROMPE!", 540, 1150, t, en(0) - 1.6, size=84)
    elif i == 1:
        shaft(d); ecar(d, 540, 820)
        for k in range(6):
            a = clamp((u - 0.6 - k * 0.2) / 0.2)
            if a > 0: text(d, (480 + k * 24, 420 + (k % 2) * 40), str(k + 1), 30, YEL, a=255 * a)
        if u > 2.6: stamp(img, "1 CABLE BASTA", 540, 1250, t, st(1) + 2.6, size=70, face=GREEN)
    elif i == 2:
        shaft(d)
        k = clamp((u - 0.3) / 1.2); bk = u > 1.5
        ecar(d, 540, 600 + 300 * eo(k) if not bk else 900, cut=6, brakes=bk)
        if bk: stamp(img, "¡FRENO!", 540, 450, t, st(2) + 1.5, size=86, face=GREEN)
        if u > 3.0: pill(img, 540, 1300, "ELISHA OTIS · 1800s", 48, t, st(2) + 3.0, face=YEL)
    elif i == 3:
        shaft(d); ecar(d, 540, 820, brakes=True)
        bolt(d, 820, 420, 760, 700, t, w=8)
        pill(img, 540, 1250, "SIN CORRIENTE = FRENADO", 46, t, st(3) + 1.0, face=CYAN)
    elif i == 4:
        skyscraper(d, 600, 1350, 1.0)
        hit = st(4) + 2.4
        if t < hit: k = clamp((u - 0.4) / 2.0); plane(d, 120 + 420 * k, 520 + 20 * k, 0.6)
        flash(d, 600, 560, t, hit, (255, 160, 60))
        if t > hit: glow(d, 600, 560, 60, (255, 140, 40), 200)
        text(d, (300, 430), "1945", 90, YEL)
    elif i == 5:
        shaft(d, y0=300, y1=1400)
        k = clamp(u / 2.0)
        ecar(d, 540, 400 + 800 * k * k, cut=6, top=300)
        counter(d, lambda v: f"{int(v)} PISOS", 820, 700, t, st(5) + 0.2, 2.0, 60, YEL, 75)
        if u > 2.6: stamp(img, "¡SOBREVIVIÓ!", 540, 520, t, st(5) + 2.6, size=80, face=GREEN)
        if u > 4.0: pill(img, 540, 1300, "RÉCORD GUINNESS", 50, t, st(5) + 4.0, face=YEL)
    elif i == 6:
        shaft(d); ecar(d, 540, 760)
        share_plane(img, t, st(6) + 0.8, y=1040)
        if t > en(6) - 1.4: text(d, (540, 1340), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def sandpit(d, t, y=900):
    d.rectangle([0, P(300), P(W), P(y)], fill=(140, 200, 240, 255))
    d.rectangle([0, P(y), P(W), P(1400)], fill=(200, 160, 100, 255))
    for k in range(14):
        x = (k * 83) % W; yy = y + 40 + (k * 61) % 400
        d.ellipse([P(x - 40), P(yy - 6), P(x + 40), P(yy + 6)], fill=(180, 140, 85, 255))
def sunk(img, d, x, y, depth, s=1.0, t=0, panic=False):
    lay = layer(); figure(lay, x + (12 * math.sin(t * 14) if panic else 0), y - 150 * s * (1 - depth), s, arms=1 if panic else 0.4)
    img.alpha_composite(lay)
    sandpit_top = 900
    d.rectangle([0, P(sandpit_top), P(W), P(1400)], fill=(200, 160, 100, 255))
    d.ellipse([P(x - 150 * s), P(sandpit_top - 20), P(x + 150 * s), P(sandpit_top + 30)], fill=(170, 130, 80, 255))
def AR_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sandpit(d, t); k = clamp((t - 1.0) / 3.0)
        sunk(img, d, 540, 820 + 80 * k, k, 1.0, t)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.8: cross_out(d, 540, 760, 170); stamp(img, "MITO", 540, 1150, t, en(0) - 1.6, size=90)
    elif i == 1:
        a1, a2 = clamp((u - 0.4) / 0.6), clamp((u - 1.4) / 0.6)
        d.rounded_rectangle([P(160), P(1100 - 500 * a1), P(440), P(1100)], P(20), fill=(200, 160, 100, 255))
        d.rounded_rectangle([P(640), P(1100 - 250 * a2), P(920), P(1100)], P(20), fill=SKIN + (255,))
        text(d, (300, 1160), "ARENA: 2", 44, YEL); text(d, (780, 1160), "TÚ: 1", 44, SKIN)
        if u > 2.8: stamp(img, "¡FLOTAS!", 540, 480, t, st(1) + 2.8, size=90, face=GREEN)
    elif i == 2:
        sandpit(d, t); sunk(img, d, 540, 900, 0.6, 1.0, t)
        d.line([P(820), P(880), P(940), P(880)], fill=YEL + (255,), width=I(6))
        text(d, (880, 830), "CINTURA", 40, YEL)
    elif i == 3:
        sandpit(d, t); k = clamp(u / 3.0)
        sunk(img, d, 540, 900 + 60 * k, 0.6 + 0.2 * k, 1.0, t, panic=True)
        stamp(img, "¡NO TE MUEVAS!", 540, 480, t, st(3) + 1.6, size=70)
    elif i == 4:
        car(d, 540, 760 - 80 * abs(math.sin(t * 2)), 2.2)
        d.polygon([(P(540), P(460)), (P(480), P(540)), (P(600), P(540))], fill=GREEN + (255,))
        text(d, (540, 1050), "= SACAR UN PIE", 70, YEL)
        if u > 3.0: pill(img, 540, 1250, "NO DEJES QUE TE JALEN", 48, t, st(4) + 3.0, face=RED, fg=WHITE)
    elif i == 5:
        sandpit(d, t); k = clamp((u - 1.0) / 3.5)
        sunk(img, d, 540, 900 - 140 * k, 0.6 - 0.5 * k, 1.0, t)
        for j in range(6):
            yy = 920 + ((u * 60 + j * 20) % 80)
            d.ellipse([P(470 + j * 25 - 6), P(yy - 6), P(470 + j * 25 + 6), P(yy + 6)], fill=(120, 190, 240, 230))
        pill(img, 540, 450, "QUIETO + DESPACIO", 56, t, st(5) + 0.4, face=GREEN)
    elif i == 6:
        sandpit(d, t)
        share_plane(img, t, st(6) + 0.8, y=1000)
        if t > en(6) - 1.4: text(d, (540, 1340), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

def mountain(d, peak=(620, 420)):
    d.polygon([(P(-50), P(1400)), (P(250), P(900)), (P(400), P(1000)), (P(peak[0]), P(peak[1])), (P(820), P(700)), (P(1130), P(1400))], fill=(110, 120, 140, 255))
    d.polygon([(P(peak[0]), P(peak[1])), (P(540), P(560)), (P(580), P(600)), (P(640), P(560)), (P(700), P(580)), (P(760), P(620))], fill=(245, 248, 255, 255))
def mpos(f):
    pts = [(250, 1220), (400, 1000), (520, 760), (620, 420)]
    seg = min(2, int(f * 3)); g = f * 3 - seg
    (x0, y0), (x1, y1) = pts[seg], pts[seg + 1]
    return x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
def o2bar(img, frac, t, t0):
    d = ImageDraw.Draw(img, "RGBA")
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d.rounded_rectangle([P(80), P(1290), P(1000), P(1350)], P(30), fill=(255, 255, 255, 60))
    col = GREEN if frac > 0.6 else (YEL if frac > 0.4 else RED)
    d.rounded_rectangle([P(80), P(1290), P(80 + 920 * frac), P(1350)], P(30), fill=col + (255,))
    text(d, (540, 1250), f"OXÍGENO: {int(frac * 100)}%", 40, WHITE)
def EV_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        mountain(d); x, y = mpos(0.05); figure(img, x, y - 55, 0.5)
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        if t > en(0) - 1.6: stamp(img, "SIN OXÍGENO", 540, 560, t, en(0) - 1.6, size=72)
    elif i == 1:
        mountain(d); f = 0.05 + 0.3 * clamp(u / 2.5); x, y = mpos(f); figure(img, x, y - 55, 0.5)
        depth_gauge(img, 5500 * clamp(u / 2.5), 8849, col=CYAN, y0=1300, y1=420) if False else None
        text(d, (820, 1060), "5,500 m", 56, CYAN)
        o2bar(img, 1 - 0.5 * clamp(u / 2.5), t, st(1))
    elif i == 2:
        mountain(d)
        d.rectangle([0, P(300), P(W), P(720)], fill=(200, 30, 50, 70))
        d.line([P(0), P(720), P(W), P(720)], fill=RED + (255,), width=I(5))
        text(d, (200, 680), "8,000 m", 44, RED, anchor="mm")
        f = 0.35 + 0.4 * clamp(u / 3); x, y = mpos(f); figure(img, x, y - 55, 0.5)
        if u > 1.2: stamp(img, "ZONA DE LA MUERTE", 540, 480, t, st(2) + 1.2, size=62)
        o2bar(img, 0.5 - 0.12 * clamp(u / 3), t, st(2))
    elif i == 3:
        mountain(d); x, y = mpos(0.96 + 0.04 * clamp(u / 3)); figure(img, x + 6 * math.sin(t * 3), y - 55, 0.5, rot=8 * math.sin(t * 2))
        o2bar(img, 0.33, t, st(3))
        text(d, (820, 380), "8,849 m", 60, YEL)
    elif i == 4:
        lay = layer(); dd = ImageDraw.Draw(lay)
        dd.rectangle([P(220), P(520), P(860), P(1120)], fill=WHITE + (255,))
        for k in range(7): dd.line([P(270), P(600 + k * 60), P(810), P(600 + k * 60)], fill=(180, 190, 210, 255), width=I(3))
        dd.text((P(540), P(560)), "1978", font=F(BLACK, 60), fill=INK + (255,), anchor="mm")
        place(img, lay, 540, 820, back((u - 0.2) / 0.4), -4)
        if u > 2.0: stamp(img, "IMPOSIBLE", 540, 840, t, st(4) + 2.0, size=90)
    elif i == 5:
        mountain(d)
        for k in range(2): figure(img, 590 + k * 70, 380, 0.3, col=((255, 90, 90), (90, 140, 255))[k], arms=1)
        d.line([P(625), P(300), P(625), P(380)], fill=WHITE + (255,), width=I(5)); d.polygon([(P(625), P(300)), (P(690), P(320)), (P(625), P(340))], fill=YEL + (255,))
        if u > 0.8: stamp(img, "¡LO LOGRARON!", 540, 1120, t, st(5) + 0.8, size=76, face=GREEN)
    elif i == 6:
        mountain(d)
        share_plane(img, t, st(6) + 0.8, y=1040)
        if t > en(6) - 1.4: text(d, (540, 1340), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))


# =============== SUPONGAMOS: ESTRATOSFERA ===============
def strato_sky(d, dark=1.0):
    for k in range(24):
        y = 260 + k * 50; f = k / 23
        top = (2, 4, 14); bot = (30, 70, 150)
        c = tuple(int(a + (b - a) * (f ** 2.2) * (1.15 - 0.4 * dark)) for a, b in zip(top, bot))
        d.rectangle([0, P(y), P(W), P(y + 52)], fill=c + (255,))
def platform(d, x, y):
    OUT = (18, 22, 34, 255)
    d.rectangle([P(x - 156), P(y + 34), P(x + 156), P(y + 306)], fill=OUT)
    for k in range(30):
        f = k / 29; c = int(120 + 70 * math.sin(f * 3.1) ** 2)
        d.rectangle([P(x - 150 + f * 300), P(y + 40), P(x - 150 + (f + 1 / 29) * 300 + 1), P(y + 300)], fill=(c, c + 4, c + 16, 255))
    for bx in (-130, 130):
        for by in (60, 280): d.ellipse([P(x + bx - 6), P(y + by - 6), P(x + bx + 6), P(y + by + 6)], fill=(90, 94, 110, 255))
    d.rounded_rectangle([P(x - 156), P(y - 6), P(x + 156), P(y + 46)], P(14), fill=OUT)
    d.rounded_rectangle([P(x - 150), P(y), P(x + 150), P(y + 40)], P(12), fill=(215, 218, 228, 255))
    d.rectangle([P(x - 150), P(y + 32), P(x + 150), P(y + 40)], fill=(250, 140, 50, 255))
    d.rounded_rectangle([P(x - 90), P(y + 80), P(x + 90), P(y + 260)], P(20), fill=(20, 24, 40, 255))
    d.line([P(x - 150), P(y + 300), P(x - 220), P(y - 600)], fill=(220, 220, 230, 160), width=I(4))
    d.line([P(x + 150), P(y + 300), P(x + 220), P(y - 600)], fill=(220, 220, 230, 160), width=I(4))
def suit(img, x, y, s, rot=0, t=0, helmet=True):
    figure(img, x, y, s, rot=rot, col=(235, 235, 240), arms=1, legs=0.8)
    if helmet:
        lay = Image.new("RGBA", (I(300 * s), I(400 * s)), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        cx, cy = 150 * s, 200 * s
        dd.ellipse([P(cx - 58 * s), P(cy - 172 * s), P(cx + 58 * s), P(cy - 58 * s)], outline=(255, 255, 255, 255), width=I(8 * s), fill=(160, 210, 255, 70))
        dd.arc([P(cx - 40 * s), P(cy - 150 * s), P(cx + 10 * s), P(cy - 100 * s)], 190, 260, fill=(255, 255, 255, 200), width=I(6 * s))
        if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
        img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))
def chute(d, x, y, k):
    if k <= 0: return
    w = 320 * k; h = 200 * k
    d.chord([P(x - w - 6), P(y - h - 6), P(x + w + 6), P(y + h + 6)], 180, 360, fill=(30, 20, 30, 255))
    d.chord([P(x - w), P(y - h), P(x + w), P(y + h)], 180, 360, fill=(255, 90, 80, 255))
    for j in range(-3, 4, 2):
        a0 = 180 + (j + 3) * 180 / 7; d.pieslice([P(x - w), P(y - h), P(x + w), P(y + h)], a0, a0 + 180 / 7, fill=(255, 255, 255, 255))

    for j in range(-2, 3):
        d.chord([P(x + j * w / 2.5 - w / 5), P(y - h * 0.15), P(x + j * w / 2.5 + w / 5), P(y + h * 0.15)], 0, 180, fill=(220, 60, 60, 255))
    for j in (-1, -0.5, 0, 0.5, 1):
        d.line([P(x + j * w * 0.95), P(y), P(x), P(y + 300 * k)], fill=(240, 240, 240, 200), width=I(3))

_SKY = {}
def sky_img(variant):
    if variant in _SKY: return _SKY[variant]
    Wp, Hp = W * K, H * K
    y = np.linspace(0, 1, Hp)[:, None]; x = np.linspace(-1, 1, Wp)[None, :]
    top = np.array([1, 2, 10.0]); mid = np.array([8, 14, 46.0]); bot = np.array([40, 90, 190.0])
    f = np.clip(y, 0, 1)
    arr = top * (1 - f)[..., None] + mid * f[..., None]
    hz = np.clip((y - 0.55) / 0.35, 0, 1) ** 2.2
    arr = arr * (1 - hz)[..., None] + bot * hz[..., None] + 0 * x[..., None]
    r = np.random.RandomState(31 + variant)
    neb = np.zeros((Hp // 8, Wp // 8, 3))
    for cx, cy, rr, col in ((0.2, 0.25, 0.35, (70, 30, 120)), (0.85, 0.15, 0.3, (20, 70, 110)), (0.6, 0.45, 0.25, (90, 30, 80))):
        yy, xx = np.mgrid[0:Hp // 8, 0:Wp // 8]
        g = np.exp(-(((xx / (Wp / 8)) - cx) ** 2 + ((yy / (Hp / 8)) * 1.78 / 1.78 - cy) ** 2 * 3) / (rr ** 2 * 0.4))
        neb += g[..., None] * np.array(col, float)
    n = r.rand(Hp // 64, Wp // 64)
    n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((Wp // 8, Hp // 8), Image.BICUBIC), float) / 255
    neb *= (0.4 + 0.9 * n)[..., None]
    neb = np.asarray(Image.fromarray(np.clip(neb, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(6)).resize((Wp, Hp), Image.BICUBIC).filter(ImageFilter.GaussianBlur(24)), float)
    arr = arr + neb * 0.55 * (1 - hz)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
    st_l = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(st_l)
    for k in range(420):
        sx, sy = r.rand() * Wp, r.rand() * Hp * 0.75
        m = r.rand() ** 4; rad = 1.2 + 4.5 * m; a = int(90 + 165 * r.rand())
        tint = [(255, 255, 255), (200, 220, 255), (255, 230, 200)][k % 3]
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (a,))
    glowl = st_l.filter(ImageFilter.GaussianBlur(6))
    im.alpha_composite(glowl); im.alpha_composite(glowl); im.alpha_composite(st_l)
    _SKY[variant] = im
    return im
def sky(img, t, variant=0, dark=0.0):
    img.paste(sky_img(variant), (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))
    d = ImageDraw.Draw(img, "RGBA")
    r2 = np.random.RandomState(5)
    for k in range(18):
        x, y = r2.rand() * W, 260 + r2.rand() * 1000
        a = int(120 + 120 * math.sin(t * 2.5 + k * 1.7))
        rr = 3 + 2 * r2.rand()
        d.ellipse([P(x - rr * 0.6), P(y - rr * 0.6), P(x + rr * 0.6), P(y + rr * 0.6)], fill=(int(150 + a * 0.4), int(160 + a * 0.37), 255, 255))

def glow2(img, x, y, r, col, a=110, n=7):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); glow(ImageDraw.Draw(lay, "RGBA"), x, y, r, col, a, n); img.alpha_composite(lay)
def _shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def astronaut(img, x, y, s, rot=0, arms=0.6, legs=0.4, helmet=True, suitc=(236, 238, 244), t=0, wave=False):
    S = 2.2
    w, h = int(P(420 * s)), int(P(520 * s))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = w / 2, h / 2 + P(20 * s)
    def Q(a, b): return (cx + P(a * s), cy + P(b * s))
    OUT = (18, 22, 34, 255); lw = int(P(5 * s))
    dark = _shade(suitc, 0.72); mid = _shade(suitc, 0.88)
    def limb(p0, p1, wd, col):
        d.line([Q(*p0), Q(*p1)], fill=OUT, width=int(P((wd + 10) * s)))
        for p in (p0, p1): d.ellipse([Q(p[0] - (wd + 10) / 2, p[1] - (wd + 10) / 2), Q(p[0] + (wd + 10) / 2, p[1] + (wd + 10) / 2)], fill=OUT)
        d.line([Q(*p0), Q(*p1)], fill=col + (255,), width=int(P(wd * s)))
        for p in (p0, p1): d.ellipse([Q(p[0] - wd / 2, p[1] - wd / 2), Q(p[0] + wd / 2, p[1] + wd / 2)], fill=col + (255,))
        d.line([Q(p0[0] - wd * 0.2, p0[1]), Q(p1[0] - wd * 0.2, p1[1])], fill=_shade(col, 1.08) + (255,), width=int(P(wd * 0.25 * s)))
    # backpack
    d.rounded_rectangle([Q(-62, -78), Q(62, 46)], int(P(22 * s)), fill=(150, 156, 170, 255), outline=OUT, width=lw)
    # legs
    lx = 34 + 30 * legs
    for sx in (-1, 1):
        limb((sx * 22, 40), (sx * lx, 150), 40, mid if sx > 0 else suitc)
        d.rounded_rectangle([Q(sx * lx - 26, 140), Q(sx * lx + 26, 178)], int(P(14 * s)), fill=(70, 74, 90, 255), outline=OUT, width=lw)
    # arms
    la = math.radians(-150 + 100 * (1 - arms)); ra = math.radians(-30 - 100 * (1 - arms))
    if wave: ra = math.radians(-60 + 25 * math.sin(t * 10))
    for sx, an in ((-1, la), (1, ra)):
        sh = (sx * 50, -52); el = (sh[0] + math.cos(an) * 62, sh[1] + math.sin(an) * 62)
        hn = (el[0] + math.cos(an + sx * 0.35) * 56, el[1] + math.sin(an + sx * 0.35) * 56)
        limb(sh, el, 36, suitc if sx < 0 else mid); limb(el, hn, 32, suitc if sx < 0 else mid)
        d.ellipse([Q(hn[0] - 22, hn[1] - 22), Q(hn[0] + 22, hn[1] + 22)], fill=(250, 140, 50, 255) if helmet else (236, 190, 150, 255), outline=OUT, width=lw)
    # torso
    d.rounded_rectangle([Q(-52, -82), Q(52, 58)], int(P(30 * s)), fill=suitc + (255,), outline=OUT, width=lw)
    d.rounded_rectangle([Q(10, -76), Q(46, 52)], int(P(22 * s)), fill=mid + (255,))
    if helmet:
        d.rounded_rectangle([Q(-32, -40), Q(24, 6)], int(P(8 * s)), fill=(60, 66, 84, 255), outline=OUT, width=int(lw * 0.7))
        for k, c in enumerate(((255, 80, 80), (80, 220, 130), (80, 170, 255))):
            d.ellipse([Q(-24 + k * 16, -26), Q(-14 + k * 16, -16)], fill=c + (255,))
        d.rectangle([Q(-52, 26), Q(52, 38)], fill=(250, 140, 50, 255))
    else:
        d.rectangle([Q(-52, 26), Q(52, 38)], fill=_shade(suitc, 0.6) + (255,))
    # head
    if helmet:
        d.ellipse([Q(-62, -192), Q(62, -70)], fill=suitc + (255,), outline=OUT, width=lw)
        d.ellipse([Q(-46, -170), Q(46, -96)], fill=(30, 26, 20, 255), outline=OUT, width=int(lw * 0.8))
        vis = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(vis)
        for k in range(12):
            f = k / 11
            col = (int(255 - 40 * f), int(200 - 90 * f), int(80 - 50 * f), 255)
            dv.ellipse([Q(-42 + 3 * k, -166 + 3 * k), Q(42 - 3 * k, -100 - 1 * k)], fill=col)
        lay.alpha_composite(vis)
        d.arc([Q(-34, -160), Q(10, -116)], 190, 260, fill=(255, 255, 255, 230), width=int(P(7 * s)))
        d.ellipse([Q(16, -150), Q(26, -140)], fill=(255, 255, 255, 220))
    else:
        d.ellipse([Q(-48, -176), Q(48, -80)], fill=(236, 190, 150, 255), outline=OUT, width=lw)
        d.chord([Q(-52, -184), Q(52, -110)], 180, 360, fill=(60, 36, 26, 255))
        for sx in (-18, 18):
            d.ellipse([Q(sx - 8, -134), Q(sx + 8, -116)], fill=(20, 20, 30, 255))
            d.ellipse([Q(sx - 2, -132), Q(sx + 3, -127)], fill=(255, 255, 255, 255))
        d.ellipse([Q(-12, -104), Q(12, -92)], fill=(150, 50, 50, 255))
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    sh_ = lay.getchannel("A").filter(ImageFilter.GaussianBlur(P(14 * s)))
    glowl = Image.new("RGBA", lay.size, (140, 190, 255, 0)); glowl.putalpha(sh_.point(lambda v: int(v * 0.35)))
    img.alpha_composite(glowl, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))

_LS = {}
def landscape(img, t, k):
    key = round(k, 2)
    if key not in _LS or True:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None]
        hi = np.array([18, 40, 100.0]) * (1 - k) + np.array([70, 140, 225.0]) * k
        lo = np.array([60, 110, 190.0]) * (1 - k) + np.array([200, 225, 245.0]) * k
        f = np.clip((y - 0.1) / 0.6, 0, 1)
        arr = hi * (1 - f)[..., None] + lo * f[..., None] + np.zeros((1, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
    else: im = _LS[key]
    img.paste(im, (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    glow2(img, 860, 420, 90, (255, 245, 215), int(160 * k), 8)
    base = 1420 - 300 * k
    for li, (amp, off, col) in enumerate(((120, 0.0, (110, 140, 170)), (80, 1.7, (70, 120, 90)), (50, 3.1, (50, 110, 60)))):
        yb = base + li * 90
        pts = [(0, P(H))] + [(P(x), P(yb - amp * (0.5 + 0.5 * math.sin(x / 160 + off)) * (0.6 + 0.4 * math.sin(x / 57 + off * 2)))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
        c = tuple(int(v * (0.7 + 0.3 * k)) for v in col)
        d.polygon(pts, fill=c + (255,))
    for j in range(7):
        x = 80 + j * 155; yb = base + 200 + 14 * math.sin(j * 1.3)
        d.rectangle([P(x - 7), P(yb - 50), P(x + 7), P(yb)], fill=(70, 50, 35, 255))
        for r_, c_ in ((48, (30, 90, 45)), (40, (45, 120, 60)), (26, (70, 150, 80))):
            d.ellipse([P(x - r_ - (48 - r_) * 0.3), P(yb - 70 - r_), P(x + r_ - (48 - r_) * 0.3), P(yb - 70 + r_)], fill=c_ + (255,))

def ST_scene(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 0)
        put_sphere(img, 540, 1560, 600, t * 0.04)
        platform(d, 540, 640)
        jump = en(0) - 0.8
        if t < jump: astronaut(img, 540, 520 + 4 * math.sin(t * 3), 0.62, arms=0.2, legs=0.1)
        else:
            k = eo(clamp((t - jump) / 0.9)); astronaut(img, 540 + 60 * k, 520 + 420 * k, 0.62, rot=-90 * k, arms=0.2 + 0.8 * k, legs=0.1 + 0.6 * k)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 250, 460, "39 KM", 54, t, 1.2, face=CYAN)
        if t > jump: stamp(img, "¡SALTA!", 800, 470, t, jump, size=84, rot=8)
    elif i == 1:
        sky(img, t, 1, 0.2)
        put_sphere(img, 540, 1700, 700, t * 0.03)
        frac = 0.75 - 0.6 * eo(clamp((u - 0.3) / 1.6))
        thermo(d, 230, 780, frac, "", CYAN)
        counter(d, lambda v: f"{-int(v)} °C", 650, 760, t, st(1) + 0.3, 1.6, 120, CYAN, 70)
        if u > 2.4: pill(img, 650, 960, "CIELO NEGRO", 56, t, st(1) + 2.4, face=(30, 30, 50), fg=WHITE)
    elif i == 2:
        sky(img, t, 2, 0.1)
        astronaut(img, 540, 880, 1.05, arms=0.15, legs=0.1, helmet=False, suitc=(230, 80, 80))
        for k in range(10):
            yy = 720 - ((u * 150 + k * 26) % 260)
            xx = 540 + (k % 5 - 2) * 18 + 6 * math.sin(t * 5 + k)
            d.ellipse([P(xx - 10), P(yy - 10), P(xx + 10), P(yy + 10)], outline=CYAN + (230,), width=I(3))
        pill(img, 540, 400, "19 KM · LÍNEA DE ARMSTRONG", 42, t, st(2) + 0.5, face=YEL)
        if u > 2.6: stamp(img, "¡HIERVE!", 540, 1220, t, st(2) + 2.6, size=96)
    elif i == 3:
        sky(img, t, 0, 0.25)
        speedlines(d, t, 30, WHITE, vertical=True, a=170)
        sh = 1 + 0.03 * math.sin(t * 50)
        for k in range(4):
            r = 150 + k * 70
            d.arc([P(540 - r), P(900 - r * 0.6), P(540 + r), P(900 + r * 1.4)], 200, 340, fill=(200, 230, 255, 160 - k * 30), width=I(8))
        astronaut(img, 540 + 4 * math.sin(t * 40), 900, 0.78 * sh, rot=180, arms=0.9, legs=0.5)
        counter(d, lambda v: f"{int(v):,} km/h", 540, 430, t, st(3) + 0.4, 2.6, 100, YEL, 1357)
        if u > 3.6: stamp(img, "MACH 1.25", 540, 1230, t, st(3) + 3.6, size=90, face=RED)
    elif i == 4:
        sky(img, t, 1, 0.3)
        sp = 360 * u + 300 * u * u
        astronaut(img, 540, 840, 0.82, rot=sp % 360, arms=1, legs=0.9)
        for k in range(3):
            an = t * 9 + k * 2.1
            d.arc([P(300), P(600), P(780), P(1080)], math.degrees(an) % 360, math.degrees(an) % 360 + 50, fill=WHITE + (200,), width=I(10))
        red = clamp((u - 1.4) / 2.2)
        if red > 0: img.alpha_composite(Image.new("RGBA", img.size, (160, 0, 0, int(120 * red))))
        pill(img, 540, 420, "GIRO SIN CONTROL", 56, t, st(4) + 0.3, face=RED, fg=WHITE)
        if u > 3.2: stamp(img, "¡DESMAYO!", 540, 1230, t, st(4) + 3.2, size=96)
    elif i == 5:
        skyk = eo(clamp(u / 3.0))
        landscape(img, t, skyk)
        open_ = eo(clamp((u - 1.4) / 0.6))
        fy = 820 + 40 * math.sin(t * 2)
        chute(d, 540, fy - 330, open_)
        astronaut(img, 540, fy, 0.62, rot=0 if open_ > 0.5 else 30 * math.sin(t * 6), arms=0.95 if open_ > 0.5 else 0.6, legs=0.2)
        cnt = min(259, int(259 * clamp(u / 1.4)))
        timechip(img, f"{cnt // 60}:{cnt % 60:02d}", t, st(5), y=1130, col=YEL)
        if u > 3.0: pill(img, 540, 1270, "≈ 10 MIN AL SUELO", 54, t, st(5) + 3.0, face=GREEN)
    elif i == 6:
        sky(img, t, 2)
        put_sphere(img, 540, 1560, 600, t * 0.04)
        pill(img, 540, 380, "2012 · RÉCORD REAL", 52, t, st(6) + 0.3, face=YEL)
        share_plane(img, t, st(6) + 1.8, y=880)
        if t > en(6) - 1.4: text(d, (540, 1180), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

SCN = {"estratosfera": ST_scene, "elevador": EL_scene, "arenas": AR_scene, "everest": EV_scene, "rayo": RA_scene, "avion": AV_scene, "jupiter": JU_scene, "cavar": CA_scene, "marianas": MA_scene, "sintraje": SI_scene, "sol": SO_scene, "humanos": HU_scene, "negro": NE_scene, "animales": AN_scene, "historia": HI_scene, "espacio": ES_scene, "voyager": V_scene, "gta": G_scene, "hera": H_scene, "luna": L_scene, "cuerpo": C_scene, "luz": LZ_scene, "tierra": T_scene, "datos": D_scene, "agujero": A_scene}.get(VID)
if SCN is None:
    exec(open(os.path.join(ROOT, VID, "scenes.py"), encoding="utf-8").read(), globals())
    SCN = SCENE
IMPACT = {"estratosfera": [en(0) - 0.8, st(2) + 2.6, st(3) + 3.6, st(4) + 3.2],
          "tierra": [en(0) - 0.7, st(2) + 1.6, st(4) + 1.2],
          "datos": [en(1) - 1.0, en(2) - 1.0, en(3) - 1.0, en(5) - 1.0],
          "agujero": [en(0) - 0.7, st(2) + 3.0],
          "luna": [en(0) - 0.7, st(2) + 3.2, st(3) + 3.6],
          "cuerpo": [st(4) + 3.0],
          "luz": [en(0) - 1.2, st(5) + 4.0],
          "voyager": [en(0) - 0.8, en(2) - 1.2],
          "sol": [en(0) - 2.3, st(2)], "cavar": [st(2) + 3.4, st(4) + 3.6], "rayo": [en(0) - 0.9, st(3) + 0.8], "elevador": [en(0) - 1.6, st(2) + 1.5, st(4) + 2.4, st(5) + 2.0], "arenas": [en(0) - 1.6], "everest": [st(4) + 2.0], "avion": [en(0) - 1.6], "jupiter": [st(1) + 0.6, st(4) + 4.0], "marianas": [st(4) + 0.6], "sintraje": [en(0) - 1.4, st(1) + 1.6, st(4) + 3.0], "humanos": [en(0) - 2.6], "negro": [st(2) + 2.4, en(4) - 1.8],
          "animales": [st(5) + 3.6], "historia": [st(1) + 3.4, st(3) + 1.8, st(5) + 3.8], "espacio": [st(5) + 3.2],
          "gta": [en(0) - 1.0, st(2) + 1.2, st(2) + 2.6, st(5) + 3.4],
          "hera": [en(0) - 1.0, st(1) + 2.6, st(3) + 0.3]}.get(VID) or IMPACT_LIST

# ---------------- captions (viral style) ----------------
def words_of(i):
    out = []
    for w in S[i][1].split():
        out.append((w.replace("*", ""), w.startswith("*")))
    return out
def caption(img, t):
    for i, (s0, s1) in enumerate(L):
        nxt = L[i + 1][0] if i + 1 < len(L) else TOTAL + 1
        if not (s0 - 0.05 <= t < nxt - 0.02): continue
        ws = words_of(i); n = len(ws)
        wts = [len(w) + 3 for w, _ in ws]; tot = sum(wts); starts = []; acc = 0
        for wv in wts: starts.append(s0 + (s1 - s0) * acc / tot); acc += wv
        cur = max([k for k in range(n) if starts[k] <= t] or [0])
        d = ImageDraw.Draw(img, "RGBA"); size = 96; f = F(BLACK, size); sp = max(d.textlength(" ", font=f), P(28))
        chunks, ch, cw = [], [], 0
        for k, (w, stt) in enumerate(ws):
            ww = d.textlength(w.upper(), font=f)
            if ch and (len(ch) >= 3 or cw + sp + ww > P(920)):
                chunks.append(ch); ch, cw = [], 0
            ww = ww * 1.06; ch.append((k, w.upper(), stt, ww)); cw += (sp if cw else 0) + ww
        if ch: chunks.append(ch)
        chn = next(c for c in chunks if cur in [x[0] for x in c])
        totw = sum(x[3] for x in chn) + sp * (len(chn) - 1)
        fct = min(1.0, P(960) / totw)
        totw *= fct; x = P(W / 2) - totw / 2; y = P(1470)
        for k, w, stt, ww in chn:
            act = k == cur; pop = eo((t - starts[k]) / 0.12) if k <= cur else 1
            col = YEL if act else ((140, 255, 160) if stt and k < cur else WHITE)
            sc = 1.12 if act else 1.0
            fs = F(BLACK, size * sc * fct); ww = ww * fct
            wwa = d.textlength(w, font=fs)
            d.text((x + ww / 2 + P(5), y + P(8) - P(14) * (1 - pop)), w, font=fs, fill=(0, 0, 0, 160), anchor="mm")
            d.text((x + ww / 2, y - P(14) * (1 - pop)), w, font=fs, fill=col + (255,), anchor="mm", stroke_width=I(9), stroke_fill=(0, 0, 0, 255))
            x += max(ww, wwa) + sp * fct
        return

def badge(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    a = clamp((t - en(0) + 0.3) / 0.4)
    if a <= 0: return
    f = F(BLACK, 40); tw = d.textlength(THEME[2], font=f) / K
    d.rounded_rectangle([P(540 - tw / 2 - 26), P(150), P(540 + tw / 2 + 26), P(214)], P(32), fill=(0, 0, 0, int(140 * a)), outline=YEL + (int(255 * a),), width=I(3))
    d.text((P(540), P(182)), THEME[2], font=f, fill=YEL + (int(255 * a),), anchor="mm")

def frame(t):
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA"); particles(d, t)
    lay = layer()
    i = next(k for k, a, b in SCENES if a <= t < b) if t < TOTAL else len(L) - 1
    q = clamp((t - st(i)) / max(0.1, en(i) - st(i)))
    SCN(i, lay, t, q)
    if VID in ("datos", "cuerpo", "animales", "historia", "espacio") and 1 <= i <= 5: num_badge(lay, i, t, st(i) - 0.1)
    z = 1.0 + 0.06 * eo(clamp((t - SCENES[i][1]) / (SCENES[i][2] - SCENES[i][1])))
    pk = 0; sx = sy = 0
    for ti in IMPACT:
        dt = t - ti
        if 0 <= dt < 0.5:
            pk += 0.08 * math.exp(-dt * 8); sx += 16 * math.exp(-dt * 7) * math.sin(dt * 70); sy += 12 * math.exp(-dt * 7) * math.cos(dt * 55)
    a0 = SCENES[i][1]; ent = 1 - eo(clamp((t - a0) / 0.25)) if i > 0 else 0
    z += pk + 0.12 * ent
    X, Y = P(540 + sx), P(860 + sy)
    lay = lay.transform(lay.size, Image.AFFINE, (1 / z, 0, P(540) - X / z, 0, 1 / z, P(860) - Y / z), resample=Image.BILINEAR)
    if ent > 0: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (1 - ent))))
    img.alpha_composite(lay)
    badge(img, t); caption(img, t)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([P(60), P(90), P(1020), P(104)], P(7), fill=(255, 255, 255, 50))
    d.rounded_rectangle([P(60), P(90), P(60 + 960 * min(1, t / TOTAL)), P(104)], P(7), fill=YEL + (255,))
    return img.convert("RGB").resize((W, H), Image.LANCZOS)

def render(k):
    _, a, b = SCENES[k]
    tmp = f"scene{k}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(round(a * FPS), round(b * FPS)):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"scene{k}.mp4")

if __name__ == "__main__":
    if sys.argv[2] == "info":
        print(TOTAL, SCENES)
    elif sys.argv[2] == "preview":
        shots = [frame(a + (b - a) * qq).resize((270, 480)) for _, a, b in SCENES for qq in (0.45, 0.93)]
        cols = 7; rows = math.ceil(len(shots) / cols)
        c = Image.new("RGB", (270 * cols, 480 * rows))
        for n, im in enumerate(shots): c.paste(im, ((n % cols) * 270, (n // cols) * 480))
        c.save("sheet.jpg", quality=85)
    elif sys.argv[2] == "full":
        frame(float(sys.argv[3])).save("full.jpg", quality=90)
    else:
        for k in sys.argv[2:]: render(int(k))
