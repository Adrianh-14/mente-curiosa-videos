import subprocess, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, K = 1080, 1920, 30, 2
import os as _os
_FD = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts")
BLACK = _os.path.join(_FD, "InterDisplay-Black.otf")
XB = _os.path.join(_FD, "InterDisplay-ExtraBold.otf")
PAPER, PAPER_E = (244, 240, 230), (205, 200, 188)
INK = (34, 34, 38)
GREEN, GREEN_D = (30, 170, 90), (20, 120, 64)
BLUE, BLUE_D, BLUE_L = (44, 96, 210), (30, 66, 160), (80, 140, 240)
SKIN, SKIN_D = (236, 186, 142), (214, 160, 118)
HAIR, HAIR_L = (72, 40, 28), (110, 66, 46)
RED = (226, 70, 60)
_fc = {}
def F(p, s):
    k = (p, int(s * K))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, max(1, int(s * K)))
    return _fc[k]
def clamp(x): return max(0.0, min(1.0, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def P(v): return v * K
def I(v): return int(round(v * K))
def layer(): return Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))

def _inv(cx, cy, s, rot):
    cx, cy = P(cx), P(cy); a = math.radians(rot)
    c, si = math.cos(a) / s, math.sin(a) / s
    return (c, si, cx - c * cx - si * cy, -si, c, cy + si * cx - c * cy)
def place(img, lay, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s <= 0.01 or alpha <= 0.01: return
    if s != 1 or rot:
        lay = lay.transform(lay.size, Image.AFFINE, _inv(cx, cy, s, rot), resample=Image.BILINEAR)
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay)

def make_bg():
    y = np.linspace(0, 1, H * K)[:, None]; x = np.linspace(-1, 1, W * K)[None, :]
    g = np.exp(-((x * 0.8) ** 2 + ((y - 0.45) * 1.6) ** 2))
    r = 8 + 22 * g; gg = 40 + 60 * g; b = 22 + 30 * g
    arr = np.stack([r + 0 * x, gg + 0 * x, b + 0 * x], axis=2)
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, W + 1, 90): d.line([P(gx), 0, P(gx), P(H)], fill=(120, 200, 150, 22), width=2)
    for gy in range(30, H + 1, 90): d.line([0, P(gy), P(W), P(gy)], fill=(120, 200, 150, 22), width=2)
    return img
BG = None

def shadow(img, cx, cy, w, h, a=90):
    w, h = int(w), int(h)
    sh = Image.new("RGBA", (P(w) * 2, P(h) * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([P(w) / 2, P(h) / 2, P(w) * 1.5, P(h) * 1.5], fill=(0, 0, 0, a))
    sh = sh.filter(ImageFilter.GaussianBlur(P(h) / 2.5))
    img.alpha_composite(sh, (int(P(cx) - P(w)), int(P(cy) - P(h))))

# ---------- paper document ----------
def doc(img, cx, cy, w, h, title, t, t0, rot=0, bars=None, bar_col=GREEN, big=None, big_col=INK,
        check=None, fill=None, fill_col=GREEN, float_amp=8):
    a = back((t - t0) / 0.5)
    if a <= 0.01: return
    cy = cy + float_amp * math.sin(t * 1.6 + cx * 0.01)
    shadow(img, cx + 14, cy + h / 2 + 20, w * 0.55, 26, 70)
    lay = layer(); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle([P(x0), P(y0 + 10), P(x1), P(y1 + 10)], P(18), fill=PAPER_E + (255,))
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], P(18), fill=PAPER + (255,))
    fs = min(64, w / max(6, len(title)) * 1.45)
    f = F(BLACK, fs); tw = d.textlength(title, font=f) / K
    d.text((P(cx - tw / 2), P(y0 + 34)), title, font=f, fill=INK + (255,))
    ly = y0 + 54 + fs
    for k, frac in enumerate((0.8, 0.6, 0.42)):
        d.rounded_rectangle([P(x0 + 44), P(ly + k * 30), P(x0 + 44 + (w - 88) * frac), P(ly + k * 30 + 12)], P(6), fill=(200, 196, 186, 255))
    if bars:
        grow = eo((t - t0 - 0.4) / 1.0)
        bx0, by = x0 + 50, y1 - 50
        bw = (w - 100) / len(bars)
        d.line([P(bx0 - 10), P(by), P(x1 - 40), P(by)], fill=(120, 116, 108, 255), width=I(4))
        for k, v in enumerate(bars):
            hh = v * (h * 0.48) * clamp(grow * len(bars) - k * 0.6)
            if hh > 1:
                d.rounded_rectangle([P(bx0 + k * bw + 8), P(by - hh), P(bx0 + (k + 1) * bw - 8), P(by)], P(6), fill=bar_col + (255,))
    if big:
        f2 = F(BLACK, big[1])
        d.multiline_text((P(cx), P(cy + big[2])), big[0], font=f2, fill=big_col + (255,), anchor="ma", align="center", spacing=P(8))
    if fill is not None:
        fx0, fy0, fx1 = x0 + 44, y1 - 90, x1 - 44
        d.rounded_rectangle([P(fx0), P(fy0), P(fx1), P(fy0 + 40)], P(20), fill=(222, 218, 206, 255))
        v = fill * eo((t - t0 - 0.5) / 1.0)
        if v > 0.02:
            d.rounded_rectangle([P(fx0), P(fy0), P(fx0 + (fx1 - fx0) * v), P(fy0 + 40)], P(20), fill=fill_col + (255,))
    place(img, lay, cx, cy, a, rot)
    if check is not None:
        ca = back((t - check) / 0.35)
        if ca > 0.01:
            l2 = layer(); d2 = ImageDraw.Draw(l2)
            kx, ky = x1 - 20, y0 + 10
            d2.ellipse([P(kx - 42), P(ky - 42), P(kx + 42), P(ky + 42)], fill=GREEN + (255,))
            d2.line([P(kx - 20), P(ky), P(kx - 5), P(ky + 16), P(kx + 22), P(ky - 16)], fill=(255, 255, 255, 255), width=I(11), joint="curve")
            place(img, l2, kx, ky, ca)

def bill(img, x, y, rot, s=1.0, alpha=1.0):
    lay = layer(); d = ImageDraw.Draw(lay)
    w, h = 190 * s, 96 * s
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)], P(10 * s), fill=(108, 190, 120, 255))
    d.rounded_rectangle([P(x - w / 2 + 10 * s), P(y - h / 2 + 10 * s), P(x + w / 2 - 10 * s), P(y + h / 2 - 10 * s)], P(8 * s), outline=(60, 140, 80, 255), width=I(4 * s))
    d.ellipse([P(x - 30 * s), P(y - 30 * s), P(x + 30 * s), P(y + 30 * s)], fill=(70, 150, 90, 255))
    f = F(BLACK, 44 * s); tw = d.textlength("$", font=f) / K
    d.text((P(x - tw / 2), P(y - 27 * s)), "$", font=f, fill=(225, 245, 225, 255))
    place(img, lay, x, y, 1.0, rot, alpha)

# ---------- character ----------
def sofia(img, cx, cy, s, t, t0=0.0, mood="neutral", arm=None, look=(0, 0), hold=None):
    """cx,cy = head centre. arm = angle in degrees (0 = straight up, negative = toward left)."""
    a = eo((t - t0) / 0.5)
    if a <= 0.01: return
    cy = cy + (1 - a) * 500 + 5 * math.sin(t * 2.0)
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    S = lambda v: P(v * s)
    def R(x0, y0, x1, y1): return [P(cx + x0 * s), P(cy + y0 * s), P(cx + x1 * s), P(cy + y1 * s)]
    # hair back
    d.rounded_rectangle(R(-200, -190, 200, 230), S(150), fill=HAIR + (255,))
    # body
    d.rounded_rectangle(R(-290, 210, 290, 900), S(170), fill=BLUE + (255,))
    for k in range(-4, 5):
        d.line([P(cx + k * 45 * s), P(cy + 420 * s), P(cx + k * 45 * s), P(cy + 900 * s)], fill=BLUE_D + (90,), width=I(4 * s))
    d.rounded_rectangle(R(-80, 170, 80, 260), S(30), fill=SKIN_D + (255,))
    d.rounded_rectangle(R(-110, 220, 110, 270), S(25), fill=BLUE_D + (255,))
    # arm
    if arm is not None:
        sx, sy = cx - 200 * s, cy + 300 * s
        ang = math.radians(arm)
        L = 650 * s
        ex, ey = sx + math.sin(ang) * L * 0.55 - 40 * s, sy - math.cos(ang) * L * 0.55
        hx, hy = sx + math.sin(ang) * L, sy - math.cos(ang) * L
        for (p0, p1) in (((sx, sy), (ex, ey)), ((ex, ey), (hx, hy))):
            d.line([P(p0[0]), P(p0[1]), P(p1[0]), P(p1[1])], fill=BLUE + (255,), width=I(100 * s), joint="curve")
            d.ellipse([P(p1[0] - 50 * s), P(p1[1] - 50 * s), P(p1[0] + 50 * s), P(p1[1] + 50 * s)], fill=BLUE + (255,))
        d.line([P(sx + 20 * s), P(sy), P(ex + 20 * s), P(ey + 10 * s)], fill=BLUE_L + (120,), width=I(16 * s))
        if hold == "glass":
            gx, gy = hx + math.sin(ang) * 170 * s, hy - math.cos(ang) * 170 * s
            d.line([P(hx), P(hy), P(gx), P(gy)], fill=(120, 72, 30, 255), width=I(34 * s))
            d.ellipse([P(gx - 130 * s), P(gy - 130 * s), P(gx + 130 * s), P(gy + 130 * s)], outline=(200, 205, 215, 255), width=I(26 * s))
            d.arc([P(gx - 90 * s), P(gy - 90 * s), P(gx + 90 * s), P(gy + 90 * s)], 200, 250, fill=(255, 255, 255, 200), width=I(12 * s))
        d.ellipse([P(hx - 56 * s), P(hy - 56 * s), P(hx + 56 * s), P(hy + 56 * s)], fill=SKIN + (255,))
    # face
    d.ellipse(R(-160, -170, 160, 190), fill=SKIN + (255,))
    # ears
    d.ellipse(R(-182, -10, -132, 60), fill=SKIN_D + (255,))
    d.ellipse(R(132, -10, 182, 60), fill=SKIN_D + (255,))
    # bangs
    d.chord(R(-176, -210, 176, 70), 180, 360, fill=HAIR + (255,))
    d.pieslice(R(-176, -140, 60, 120), 180, 260, fill=HAIR + (255,))
    d.arc(R(-120, -190, 40, -60), 200, 300, fill=HAIR_L + (255,), width=I(16 * s))
    # eyes
    blink = (t % 3.7) < 0.12
    lx, ly = look
    for sx_ in (-62, 62):
        ex, ey = cx + sx_ * s, cy + 10 * s
        if mood == "happy":
            d.arc([P(ex - 34 * s), P(ey - 20 * s), P(ex + 34 * s), P(ey + 30 * s)], 200, 340, fill=INK + (255,), width=I(11 * s))
        elif blink:
            d.line([P(ex - 34 * s), P(ey), P(ex + 34 * s), P(ey)], fill=INK + (255,), width=I(9 * s))
        else:
            d.ellipse([P(ex - 38 * s), P(ey - 38 * s), P(ex + 38 * s), P(ey + 38 * s)], fill=(255, 255, 255, 255))
            px, py = ex + lx * 14 * s, ey + ly * 14 * s
            d.ellipse([P(px - 20 * s), P(py - 20 * s), P(px + 20 * s), P(py + 20 * s)], fill=INK + (255,))
            d.ellipse([P(px - 4 * s), P(py - 14 * s), P(px + 6 * s), P(py - 4 * s)], fill=(255, 255, 255, 255))
        # brows
        tilt = {"worried": 14 if sx_ < 0 else -14, "neutral": 0, "happy": 0, "think": -10 if sx_ < 0 else 4}[mood]
        d.line([P(ex - 36 * s), P(ey - 62 * s + tilt * s), P(ex + 36 * s), P(ey - 62 * s - tilt * s)], fill=HAIR + (255,), width=I(12 * s))
    # blush
    for sx_ in (-100, 100):
        d.ellipse([P(cx + sx_ * s - 36 * s), P(cy + 70 * s), P(cx + sx_ * s + 36 * s), P(cy + 104 * s)], fill=(237, 162, 134, 255))
    # nose
    d.arc(R(-14, 30, 18, 86), 120, 260, fill=SKIN_D + (255,), width=I(8 * s))
    # mouth
    if mood == "happy":
        d.chord(R(-52, 92, 52, 160), 0, 180, fill=(140, 40, 40, 255))
        d.chord(R(-36, 120, 36, 160), 200, 340, fill=(230, 110, 110, 255))
    elif mood == "worried":
        d.arc(R(-36, 120, 36, 160), 200, 340, fill=(140, 50, 40, 255), width=I(10 * s))
    else:
        d.line([P(cx - 34 * s), P(cy + 128 * s), P(cx + 34 * s), P(cy + 128 * s)], fill=(140, 50, 40, 255), width=I(10 * s))
    img.alpha_composite(lay)

# ---------- captions (top, karaoke style) ----------
def caption(img, words, t0, t1, t, y=380, size=92):
    d = ImageDraw.Draw(img, "RGBA")
    f = F(XB, size)
    n = len(words)
    if t < t0: return
    wts = [(9 if any(ch.isdigit() for ch in w) else len(w)) + 2 for w in words]
    tot = sum(wts); starts = []; acc = 0
    for wv in wts: starts.append(t0 + (t1 - t0) * acc / tot); acc += wv
    cur = max(i for i in range(n) if starts[i] <= t)
    # group words into chunks of 2 lines that fit; show the chunk containing cur
    sp = d.textlength(" ", font=f)
    chunks, line, lines, cw = [], [], [], 0
    for i, w in enumerate(words):
        ww = d.textlength(w, font=f)
        if line and cw + sp + ww > P(880):
            lines.append(line); line, cw = [], 0
            if len(lines) == 2: chunks.append(lines); lines = []
        line.append((i, w, ww)); cw += (sp if cw else 0) + ww
    if line: lines.append(line)
    if lines: chunks.append(lines)
    for ch in chunks:
        idxs = [i for ln in ch for i, _, _ in ln]
        if cur in idxs: break
    for li, ln in enumerate(ch):
        tot = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = P(W / 2) - tot / 2
        for i, w, ww in ln:
            if i <= cur:
                pop = eo((t - starts[i]) / 0.15)
                col = (255, 255, 255, 255) if i == cur else (180, 196, 186, int(170 * pop) + 40)
                dy = (1 - pop) * 16
                d.text((x, P(y + li * size * 1.12) + P(dy)), w, font=f, fill=col)
            x += ww + sp

# ---------- scenes ----------
def s1(img, t):  # 0-6
    doc(img, 330, 1000, 400, 500, "SUELDO", t, 0.2, rot=-4, big=("$$$", 120, -10), big_col=GREEN_D)
    for k in range(3):
        bill(img, 330 + 40 * math.sin(t * 2 + k), 1300 + k * 26, -8 + k * 7, alpha=eo((t - 0.6 - k * 0.2) / 0.3))
    sofia(img, 820, 1600, 0.95, t, 0.0, mood="happy" if t < 3.2 else "neutral", look=(-0.8, -0.6))
    caption(img, "¡Sofía cobraba su sueldo cada mes, y se sentía rica por unos días!".split(), 0.35, 4.3, t)

def s2(img, t):  # 6-12
    doc(img, 330, 1000, 400, 500, "SALDO", t, 0.0, rot=-4, big=("$0", 150, -20), big_col=RED)
    for k in range(6):
        st = 0.3 + k * 0.35
        x = clamp((t - st) / 1.6)
        if 0 < x < 1:
            bx = 330 + 500 * x + 60 * math.sin(k)
            by = 1150 - 1000 * eo(x) + 40 * math.sin(x * 9 + k)
            bill(img, bx, by, x * 300 * (1 if k % 2 else -1), 0.9, 1 - clamp((x - 0.75) / 0.25))
    sofia(img, 820, 1600, 0.95, t, -1, mood="worried", look=(-0.7, -0.7))
    caption(img, "Pero a fin de mes... su cuenta siempre quedaba en cero.".split(), 0.35, 3.21, t)

def s3(img, t):  # 12-19
    doc(img, 215, 1010, 300, 420, "NECESIDADES", t, 1.88, rot=-5, big=("50%", 96, -30), fill=0.5, fill_col=BLUE)
    doc(img, 540, 960, 300, 420, "GUSTOS", t, 2.41, rot=2, big=("30%", 96, -30), fill=0.3, fill_col=(240, 160, 40))
    doc(img, 865, 1010, 300, 420, "AHORRO", t, 2.89, rot=5, big=("20%", 96, -30), fill=0.2, fill_col=GREEN)
    sofia(img, 300, 1680, 0.8, t, 0.0, mood="think", look=(0.6, -0.8))
    caption(img, "Entonces aplicó la regla 50 30 20: necesidades, gustos y ahorro.".split(), 0.35, 5.11, t)

def s4(img, t):  # 19-25.5
    doc(img, 330, 1000, 420, 540, "AHORRO", t, 0.3, rot=-3, bars=[0.15, 0.3, 0.45, 0.62, 0.85], check=2.4)
    doc(img, 830, 900, 360, 440, "META", t, 0.8, rot=4, big=("Fondo de\nemergencia", 50, -30), check=3.0, float_amp=6)
    if t > 0.8:
        d = ImageDraw.Draw(img, "RGBA")
    sofia(img, 820, 1620, 0.95, t, -1, mood="happy" if t > 2.6 else "neutral", arm=-14, look=(-0.8, -0.8), hold="glass")
    caption(img, "Y un año después, ¡ya tenía su fondo de emergencia!".split(), 0.35, 3.14, t)

def s5(img, t):  # 25.5-30.5
    doc(img, 300, 980, 420, 520, "¿Y TÚ?", t, 0.0, rot=-4, big=("50/30/20", 76, 20), big_col=GREEN_D)
    sofia(img, 800, 1600, 0.95, t, -1, mood="happy", look=(-0.6, -0.3))
    caption(img, "¿Y tú, cómo divides tu sueldo? Cuéntamelo y sígueme para más.".split(), 0.35, 3.68, t)

SCENES = [(s1, 4.8), (s2, 3.8), (s3, 5.6), (s4, 4.0), (s5, 4.4)]

def frame(fn, t, dur):
    global BG
    if BG is None: BG = make_bg()
    img = BG.copy()
    fn(img, t)
    fo = min(1, t / 0.18, (dur - t) / 0.18)
    if fo < 1:
        ImageDraw.Draw(img, "RGBA").rectangle([0, 0, W * K, H * K], fill=(8, 30, 16, int(255 * (1 - max(0, fo)))))
    return img.convert("RGB").resize((W, H), Image.LANCZOS)

def render(i):
    fn, dur = SCENES[i]
    tmp = f"scene{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(int(round(dur * FPS))):
        p.stdin.write(frame(fn, k / FPS, dur).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, f"scene{i}.mp4")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ims = []
        for i, tt in [(0, 4.0), (1, 1.6), (2, 4.5), (3, 3.5), (4, 3.0)]:
            fn, dur = SCENES[i]
            ims.append(frame(fn, tt, dur).resize((432, 768)))
        c = Image.new("RGB", (432 * 5, 768))
        for i, im in enumerate(ims): c.paste(im, (i * 432, 0))
        c.save("sheet.jpg", quality=88)
    else:
        render(int(sys.argv[1]))
