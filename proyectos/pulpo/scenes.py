# PULPO — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: arrecife turquesa profundo + rayos de luz + pulpo coral-naranja, acento magenta
# (distinta del amarillo azufre de Ío y del marrón tierra de Kola)
OCT = (255, 112, 72); OCT2 = (214, 70, 52); SPOT = (255, 170, 120); SUCK = (255, 226, 200)
TEAL = (0, 210, 200); MAG = (255, 70, 160); DEEP = (2, 24, 34); BLUEB = (40, 110, 255)

_OB = {}
def reef_bg(img, t, depth=0.0, rays=1.0):
    """mar turquesa con rayos de luz animados (baja resolución)"""
    key = round(depth, 2)
    if key not in _OB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([20, 150, 170.0]) * (1 - 0.6 * depth); bot = np.array([2, 22, 40.0])
        f = np.clip(y, 0, 1) ** 0.8
        arr = top * (1 - f)[..., None] + bot * f[..., None] + 0 * x[..., None]
        _OB[key] = arr
    arr = _OB[key]
    h, w = arr.shape[:2]
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
    out = arr.copy()
    if rays > 0:
        r = np.zeros((h, w))
        for k, (x0, sl, sp) in enumerate(((-0.6, 0.35, 0.3), (-0.1, 0.25, -0.2), (0.4, 0.3, 0.25), (0.85, 0.2, -0.3), (0.15, 0.45, 0.15))):
            c = x0 + 0.08 * math.sin(t * sp * 3 + k) + sl * y
            r += np.exp(-((x - c) / (0.05 + 0.06 * y)) ** 2) * (1 - y) ** 1.4 * (0.6 + 0.4 * math.sin(t * 1.3 + k * 2))
        out = out + r[..., None] * np.array([150, 255, 240.0]) * 0.32 * rays
    # cáusticas en la parte alta
    cs = (np.sin(x * 22 + t * 1.6 + np.sin(y * 30 + t)) * np.sin(y * 26 - t * 1.2 + np.sin(x * 14))) ** 8
    out = out + (cs * np.clip(1 - y * 2.2, 0, 1))[..., None] * np.array([180, 255, 250.0]) * 0.5 * rays
    im = Image.fromarray(np.clip(out, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(im, (0, 0))

def seabed(img, base=1250, t=0, seed=2):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    pts = [(P(x), P(base - 18 * math.sin(x / 150 + seed) - 10 * math.sin(x / 47 + seed))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts + [(P(W), P(H))], fill=(214, 184, 130, 255))
    pts2 = [(P(x), P(base + 70 - 12 * math.sin(x / 90 + seed * 3))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts2 + [(P(W), P(H))], fill=(186, 152, 100, 255))
    r = np.random.RandomState(seed)
    # corales
    for k in range(5):
        cx = 60 + k * 240 + r.rand() * 60; cb = base + 10
        col = [(255, 90, 140), (120, 230, 200), (255, 180, 80), (190, 120, 255), (255, 120, 100)][(k + seed) % 5]
        for j in range(5):
            a = math.radians(-150 + j * 30 + 6 * math.sin(t * 1.5 + k + j))
            ln = 70 + 40 * r.rand()
            x1, y1 = cx + math.cos(a) * ln, cb + math.sin(a) * ln
            d.line([P(cx), P(cb), P(x1), P(y1)], fill=col + (255,), width=I(16))
            d.ellipse([P(x1 - 12), P(y1 - 12), P(x1 + 12), P(y1 + 12)], fill=col + (255,))
    img.alpha_composite(lay)

def bubbles(img, t, n=26, seed=5, a=170):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    for k in range(n):
        x0, y0, s = r.rand() * W, r.rand() * 1700, 0.4 + r.rand()
        y = 1400 - ((y0 + t * 120 * s) % 1150)
        x = x0 + 12 * math.sin(t * 2 + k)
        rr = 5 + 9 * s
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], outline=(220, 255, 255, a), width=I(3))
        d.ellipse([P(x - rr * 0.5), P(y - rr * 0.6), P(x - rr * 0.1), P(y - rr * 0.2)], fill=(255, 255, 255, a))

def arm_pts(x, y, s, k, t, reach=1.0, curl=1.0, wig=1.0, ph=0.0):
    """centro de un brazo k (0..7) que sale de (x,y) hacia abajo/afuera"""
    a0 = math.radians(205 - k * 33.0) if k < 8 else 0
    base_dir = math.radians(180 - (k - 3.5) * 20)  # abanico hacia abajo
    pts = []
    ang = math.radians(90 + (k - 3.5) * 22)
    px, py = x + (k - 3.5) * 22 * s, y
    for j in range(18):
        u = j / 17
        ang += (0.10 * math.sin(t * 2.6 + k * 1.3 + u * 4 + ph) * wig + 0.045 * curl * (1 if k >= 4 else -1) * u * 2.2)
        step = 18 * s * reach
        px += math.cos(ang) * step; py += math.sin(ang) * step
        pts.append((px, py, 30 * s * (1 - 0.82 * u)))
    return pts

def octopus(img, x, y, s, t, col=OCT, reach=1.0, wig=1.0, eyes=True, brains=0.0, look=0.0, alpha=1.0, swim=0.0):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    dark = tuple(int(c * 0.78) for c in col)
    arms = [arm_pts(x, y + 70 * s, s, k, t, reach * (1 - 0.25 * swim), 1.0 + 2.5 * swim, wig) for k in range(8)]
    order = [0, 7, 1, 6, 2, 5, 3, 4]
    for k in order:
        pts = arms[k]
        c = dark if k in (0, 7, 1, 6) else col
        for (px, py, r) in pts:
            d.ellipse([P(px - r), P(py - r), P(px + r), P(py + r)], fill=c + (255,))
        for j, (px, py, r) in enumerate(pts[2::2]):
            rr = r * 0.42
            d.ellipse([P(px - rr), P(py + r * 0.25 - rr), P(px + rr), P(py + r * 0.25 + rr)], fill=SUCK + (255,))
    # manto
    my = y - 60 * s
    d.ellipse([P(x - 150 * s), P(my - 190 * s), P(x + 150 * s), P(my + 120 * s)], fill=col + (255,))
    d.ellipse([P(x - 135 * s), P(y - 10 * s), P(x + 135 * s), P(y + 110 * s)], fill=col + (255,))
    for (sx, sy, sr) in ((-60, -150, 18), (40, -190, 14), (80, -110, 20), (-90, -60, 12), (10, -90, 10)):
        d.ellipse([P(x + sx * s - sr * s), P(my + sy * s + 60 * s - sr * s), P(x + sx * s + sr * s), P(my + sy * s + 60 * s + sr * s)], fill=SPOT + (255,))
    d.ellipse([P(x - 100 * s), P(my - 160 * s), P(x - 40 * s), P(my - 110 * s)], fill=(255, 210, 180, 150))
    if eyes:
        for sx in (-1, 1):
            ex, ey = x + sx * 66 * s, y + 10 * s
            d.ellipse([P(ex - 38 * s), P(ey - 34 * s), P(ex + 38 * s), P(ey + 34 * s)], fill=(255, 250, 235, 255))
            bl = 1.0 if (t * 0.7 + sx * 0.05) % 3.2 > 0.12 else 0.15
            px = ex + 10 * s * look
            d.ellipse([P(px - 13 * s), P(ey - 22 * s * bl), P(px + 13 * s), P(ey + 22 * s * bl)], fill=INK + (255,))
            d.ellipse([P(px - 5 * s), P(ey - 14 * s * bl), P(px + 2 * s), P(ey - 7 * s * bl)], fill=WHITE + (255,))
    if brains > 0:
        glow(d, x, my - 40 * s, 60 * s, MAG, int(200 * brains))
        for k in range(8):
            px, py, r = arms[k][7]
            glow(d, px, py, 26 * s, (255, 240, 120), int(230 * brains))
            d.ellipse([P(px - 10 * s), P(py - 10 * s), P(px + 10 * s), P(py + 10 * s)], fill=(255, 255, 200, int(255 * brains)))
    place(img, lay, x, y, 1.0, 0, alpha)
    return arms

def dog(d, x, y, s, col=(205, 150, 95)):
    dk = tuple(int(c * 0.75) for c in col)
    for lx in (-70, -40, 50, 80):
        d.rounded_rectangle([P(x + lx * s - 12 * s), P(y), P(x + lx * s + 12 * s), P(y + 90 * s)], P(10 * s), fill=dk + (255,))
    d.ellipse([P(x - 110 * s), P(y - 70 * s), P(x + 110 * s), P(y + 40 * s)], fill=col + (255,))
    d.line([P(x - 100 * s), P(y - 30 * s), P(x - 160 * s), P(y - 100 * s)], fill=col + (255,), width=I(18 * s))
    d.ellipse([P(x + 60 * s), P(y - 150 * s), P(x + 170 * s), P(y - 40 * s)], fill=col + (255,))
    d.ellipse([P(x + 140 * s), P(y - 105 * s), P(x + 200 * s), P(y - 60 * s)], fill=col + (255,))
    d.ellipse([P(x + 186 * s), P(y - 96 * s), P(x + 204 * s), P(y - 78 * s)], fill=INK + (255,))
    d.ellipse([P(x + 50 * s), P(y - 140 * s), P(x + 90 * s), P(y - 50 * s)], fill=dk + (255,))
    d.ellipse([P(x + 124 * s), P(y - 120 * s), P(x + 140 * s), P(y - 104 * s)], fill=INK + (255,))

def neuron_net(img, cx, cy, R, t, n, col, seed=3):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    pts = [(cx + R * (r.rand() * 2 - 1), cy + R * 0.7 * (r.rand() * 2 - 1)) for _ in range(40)]
    for k in range(min(n, 40)):
        x1, y1 = pts[k]; x2, y2 = pts[(k * 7 + 3) % 40]
        d.line([P(x1), P(y1), P(x2), P(y2)], fill=col + (90,), width=I(3))
    for k in range(min(n, 40)):
        x1, y1 = pts[k]
        a = 0.5 + 0.5 * math.sin(t * 5 + k * 1.7)
        glow(d, x1, y1, 10, col, int(160 * a))
        d.ellipse([P(x1 - 6), P(y1 - 6), P(x1 + 6), P(y1 + 6)], fill=(255, 255, 255, 255))

def vial(d, x, y, s, col, lvl, label, sym):
    d.rounded_rectangle([P(x - 70 * s), P(y - 220 * s), P(x + 70 * s), P(y + 160 * s)], P(60 * s), fill=(220, 245, 255, 70), outline=(240, 255, 255, 255), width=I(6))
    top = y + 150 * s - 360 * s * lvl
    if lvl > 0.01:
        d.rounded_rectangle([P(x - 60 * s), P(top), P(x + 60 * s), P(y + 150 * s)], P(52 * s), fill=col + (255,))
        d.ellipse([P(x - 40 * s), P(top + 30 * s), P(x - 20 * s), P(top + 90 * s)], fill=(255, 255, 255, 110))
    d.rounded_rectangle([P(x - 84 * s), P(y - 250 * s), P(x + 84 * s), P(y - 214 * s)], P(14 * s), fill=(240, 255, 255, 255))
    d.rounded_rectangle([P(x - 60 * s), P(y + 190 * s), P(x + 60 * s), P(y + 300 * s)], P(18 * s), fill=(255, 255, 255, 255))
    d.text((P(x), P(y + 245 * s)), sym, font=F(BLACK, 66 * s), fill=col + (255,), anchor="mm")
    text(d, (x, y - 300 * s), label, 44, WHITE, stroke=6)

def crab(d, x, y, s, t):
    c = (255, 80, 60)
    for k in range(3):
        for sx in (-1, 1):
            d.line([P(x + sx * 40 * s), P(y + (k * 14 - 10) * s), P(x + sx * 100 * s), P(y + (k * 22 + 30) * s)], fill=c + (255,), width=I(9 * s))
    for sx in (-1, 1):
        cl = 8 * math.sin(t * 6)
        d.line([P(x + sx * 50 * s), P(y - 20 * s), P(x + sx * 100 * s), P(y - 80 * s)], fill=c + (255,), width=I(12 * s))
        d.ellipse([P(x + sx * 100 * s - 30 * s), P(y - 120 * s - cl), P(x + sx * 100 * s + 30 * s), P(y - 60 * s)], fill=c + (255,))
    d.ellipse([P(x - 70 * s), P(y - 45 * s), P(x + 70 * s), P(y + 40 * s)], fill=c + (255,))
    for sx in (-1, 1):
        d.line([P(x + sx * 20 * s), P(y - 40 * s), P(x + sx * 24 * s), P(y - 70 * s)], fill=c + (255,), width=I(6 * s))
        d.ellipse([P(x + sx * 24 * s - 10 * s), P(y - 82 * s), P(x + sx * 24 * s + 10 * s), P(y - 62 * s)], fill=WHITE + (255,))
        d.ellipse([P(x + sx * 24 * s - 5 * s), P(y - 77 * s), P(x + sx * 24 * s + 5 * s), P(y - 67 * s)], fill=INK + (255,))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        reef_bg(img, t)
        seabed(img, 1280, t)
        bubbles(img, t)
        octopus(img, 540, 760 + 12 * math.sin(t * 1.8), 1.25, t, look=math.sin(t))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "5 DATOS DEL PULPO", 76, WHITE, stroke=9)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.2, face=MAG, fg=WHITE)
        if t > en(0) - 0.8: stamp(img, "¡Y SON REALES!", 540, 1230, t, en(0) - 0.8, size=80, rot=-5, face=TEAL)
    elif i == 1:
        reef_bg(img, t, 0.3, 0.7)
        bubbles(img, t, 18)
        sw = clamp((u - 2.6) / 0.8)
        oy = 1150 - 40 * eo(sw) + 6 * math.sin(t * 2)
        octopus(img, 540, oy, 0.55, t, swim=sw, wig=1 + sw)
        d = ImageDraw.Draw(img, "RGBA")
        labs = ("BRANQUIA", "BRANQUIA", "CUERPO")
        for k in range(3):
            a = back((u - 0.4 - k * 0.35) / 0.35)
            if a <= 0.01: continue
            x = 220 + k * 320; y = 700
            stop = k == 2 and sw > 0.5
            pul = 1 + (0 if stop else 0.14 * abs(math.sin(t * 7 + k)))
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            colh = (110, 110, 130) if stop else (255, 60, 100)
            if not stop: glow(dl, x, y, 90, (255, 80, 120), 110)
            heart(dl, x, y, 1.6 * pul, colh)
            dl.text((P(x), P(y + 140)), labs[k], font=F(BLACK, 40), fill=WHITE + (255,), anchor="mm", stroke_width=I(6), stroke_fill=(0, 0, 0, 220))
            place(img, lay, x, y, a)
            if stop:
                d.line([P(x - 80), P(y - 20), P(x - 20), P(y - 20), P(x), P(y - 20), P(x + 80), P(y - 20)], fill=(255, 255, 255, 255), width=I(6))
        if sw > 0.3: pill(img, 540, 915, "EL 3.º SE DETIENE AL NADAR", 40, t, st(1) + 3.0, face=(70, 80, 110), fg=WHITE)
        num_badge(img, 1, t, st(1) - 0.1)
        if u > en(1) - st(1) - 1.0: stamp(img, "¡3 CORAZONES!", 540, 540, t, en(1) - 1.0, size=72, rot=-4, face=MAG)
    elif i == 2:
        reef_bg(img, t, 0.5, 0.6)
        bubbles(img, t, 14, seed=8)
        d = ImageDraw.Draw(img, "RGBA")
        g = eo(clamp((u - 0.3) / 1.6))
        vial(d, 300, 920, 0.85, (220, 30, 50), g * 0.8, "HUMANO", "Fe")
        g2 = eo(clamp((u - 1.0) / 1.6))
        glow(d, 780, 920, 160 * g2 + 1, BLUEB, 90)
        vial(d, 780, 920, 0.85, BLUEB, g2 * 0.8, "PULPO", "Cu")
        if u > 0.9: pill(img, 300, 1250, "HIERRO", 44, t, st(2) + 0.9, face=(220, 30, 50), fg=WHITE)
        if u > 1.8: pill(img, 780, 1250, "COBRE", 44, t, st(2) + 1.8, face=(230, 140, 60), fg=WHITE)
        num_badge(img, 2, t, st(2) - 0.1)
        if u > en(2) - st(2) - 1.1: stamp(img, "¡SANGRE AZUL!", 540, 560, t, en(2) - 1.1, size=76, rot=5, face=BLUEB)
    elif i == 3:
        reef_bg(img, t, 0.8, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        n = int(40 * clamp(u / 2.5))
        neuron_net(img, 540, 760, 420, t, n, (120, 255, 230))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)} MILLONES", 540, 600, t, st(3) + 0.1, 2.2, 92, YEL, 500)
        text(d, (540, 690), "DE NEURONAS", 50, WHITE, stroke=6)
        if u > 1.8:
            a = back((u - 1.8) / 0.4)
            lay = layer(); octopus(lay, 300, 1050, 0.55, t); place(img, lay, 300, 1050, a)
        if u > 2.4:
            a = back((u - 2.4) / 0.4)
            lay = layer(); dog(ImageDraw.Draw(lay, "RGBA"), 760, 1170, 1.0); place(img, lay, 790, 1100, a)
            d = ImageDraw.Draw(img, "RGBA")
            text(d, (540, 1080), "=", 130, YEL, a=255 * min(1, a), stroke=8)
        num_badge(img, 3, t, st(3) - 0.1)
        if u > en(3) - st(3) - 1.0: stamp(img, "¡COMO UN PERRO!", 540, 1280, t, en(3) - 1.0, size=64, rot=-4, face=MAG)
    elif i == 4:
        reef_bg(img, t, 0.6, 0.8)
        seabed(img, 1330, t, seed=4)
        b = clamp((u - 0.8) / 0.8)
        octopus(img, 540, 690, 1.05, t, brains=b, wig=1.6, look=math.sin(t * 2))
        d = ImageDraw.Draw(img, "RGBA")
        # gráfico 2/3
        g = eo(clamp((u - 0.4) / 1.2))
        cx, cy, R = 880, 380, 84
        d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=(40, 40, 70, 255), outline=WHITE + (255,), width=I(5))
        if g > 0: d.pieslice([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], -90, -90 + 240 * g, fill=(255, 220, 90, 255))
        text(d, (cx, cy), "2/3", 50, INK if g > 0.6 else WHITE, stroke=0)
        if u > 1.6: pill(img, 540, 1270, "EN LOS BRAZOS", 54, t, st(4) + 1.6, face=YEL, fg=INK)
        num_badge(img, 4, t, st(4) - 0.1)
        if u > en(4) - st(4) - 1.3: stamp(img, "¡BRAZOS QUE PIENSAN!", 540, 1120, t, en(4) - 1.3, size=60, rot=-4, face=MAG)
    elif i == 5:
        reef_bg(img, t, 0.2, 1.0)
        seabed(img, 1250, t, seed=6)
        d = ImageDraw.Draw(img, "RGBA")
        # brazo gigante entrando desde la izquierda
        reach = eo(clamp(u / 1.2))
        pts = []
        for j in range(22):
            v = j / 21
            px = -80 + 760 * v * reach; py = 640 + 180 * v + 50 * math.sin(v * 5 + t * 2) * (1 - v)
            pts.append((px, py, 92 * (1 - 0.65 * v)))
        for px, py, r in pts:
            d.ellipse([P(px - r), P(py - r), P(px + r), P(py + r)], fill=OCT + (255,))
        for px, py, r in pts[1::2]:
            rr = r * 0.42
            d.ellipse([P(px - rr), P(py + r * 0.45 - rr), P(px + rr), P(py + r * 0.45 + rr)], fill=SUCK + (255,))
            d.ellipse([P(px - rr * 0.45), P(py + r * 0.45 - rr * 0.45), P(px + rr * 0.45), P(py + r * 0.45 + rr * 0.45)], fill=(230, 150, 130, 255))
        crab(d, 770, 920, 1.2, t)
        if u > 1.3:
            for k in range(6):
                a = clamp((u - 1.3 - k * 0.12) / 0.3)
                ang = -1.9 + k * 0.38
                gx, gy = 700 + 230 * math.cos(ang), 900 + 230 * math.sin(ang)
                glow(d, gx, gy, 24, (255, 240, 120), int(200 * a))
                d.ellipse([P(gx - 9), P(gy - 9), P(gx + 9), P(gy + 9)], fill=(255, 255, 255, int(255 * a)))
        if u > 1.6: pill(img, 540, 1290, "TOCAR = SABOREAR", 54, t, st(5) + 1.6, face=TEAL, fg=INK)
        num_badge(img, 5, t, st(5) - 0.1)
        if u > en(5) - st(5) - 1.1: stamp(img, "¡LO PRUEBA TODO!", 540, 560, t, en(5) - 1.1, size=70, rot=4, face=MAG)
    elif i == 6:
        reef_bg(img, t, 0.0, 1.0)
        seabed(img, 1300, t, seed=7)
        bubbles(img, t, 22, seed=9)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿CUÁL NO SABÍAS?", 86, WHITE, stroke=9)
        for k in range(5):
            a = back((u - 0.2 - k * 0.12) / 0.3)
            if a <= 0.01: continue
            x = 160 + k * 190; y = 500 + 18 * math.sin(t * 3 + k)
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.ellipse([P(x - 72), P(y - 72), P(x + 72), P(y + 72)], fill=(255, 255, 255, 255), outline=MAG + (255,), width=I(6))
            dl.text((P(x), P(y)), str(k + 1), font=F(BLACK, 84), fill=INK + (255,), anchor="mm")
            place(img, lay, x, y, a)
        octopus(img, 540, 900 + 10 * math.sin(t * 2), 0.95, t, wig=1.4, look=math.sin(t * 1.5))
        if t < en(6) - 1.5: pill(img, 540, 1260, "DIME EL NÚMERO", 62, t, st(6) + 0.8, face=YEL, fg=INK)
        else: pill(img, 540, 1260, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, en(1) - 1.0, en(2) - 1.1, en(3) - 1.0, en(4) - 1.3, en(5) - 1.1]
