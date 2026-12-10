# ANTÁRTIDA — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: noche polar (azul petróleo profundo) + auroras verde/violeta + hielo blanco-celeste
# (distinta del ámbar/óxido de Júpiter y del dorado de Saturno)
ICE = (205, 238, 255); ICE2 = (140, 200, 240); AUR = (90, 255, 170); AURV = (170, 110, 255)
POL = (6, 18, 34); CORAL = (255, 96, 110); SAND = (236, 190, 110)

_PB = {}
def polar_bg(img, t, aur=1.0, warm=0.0):
    """cielo polar con aurora animada (calculada a baja resolución)"""
    key = round(warm, 2)
    if key not in _PB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([2, 6, 16.0]); mid = np.array([6, 30, 52.0]); bot = np.array([20 + 60 * warm, 70 + 20 * warm, 100.0])
        f = np.clip(y / 0.62, 0, 1) ** 1.2
        arr = top * (1 - f)[..., None] + mid * f[..., None]
        hz = np.clip((y - 0.5) / 0.4, 0, 1) ** 1.5
        arr = arr * (1 - hz)[..., None] + bot * hz[..., None] + 0 * x[..., None]
        r = np.random.RandomState(9); stl = np.zeros((h, w))
        for k in range(260):
            sx, sy = int(r.rand() * w), int(r.rand() * h * 0.7); stl[sy, sx] = 0.4 + 0.6 * r.rand()
        _PB[key] = (arr, stl)
    arr, stl = _PB[key]
    h, w = arr.shape[:2]
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    out = arr.copy()
    if aur > 0:
        for (y0, amp, fr, sp, col, wd) in ((0.20, 0.05, 5.0, 0.5, AUR, 0.06), (0.30, 0.04, 7.0, -0.35, AURV, 0.05), (0.25, 0.03, 3.0, 0.8, (120, 255, 220), 0.035)):
            c = y0 + amp * np.sin(x * fr + t * sp) + 0.02 * np.sin(x * 17 - t * 1.1)
            dy = y - c
            band = np.where(dy < 0, np.exp(-(dy / (wd * 3.2)) ** 2), np.exp(-(dy / (wd * 0.6)) ** 2))
            streak = 0.55 + 0.45 * np.sin(x * 90 + 2 * np.sin(x * 9 + t * 0.6) + t * 0.9) ** 2
            out = out + band[..., None] * streak[..., None] * np.array(col, float) * 0.55 * aur
    tw = 0.6 + 0.4 * np.sin(t * 3 + x * 40 + y * 70)
    out = out + (stl * tw)[..., None] * np.array([230, 245, 255.0]) * (1 - 0.5 * aur)
    im = Image.fromarray(np.clip(out, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(im, (0, 0))

def ice_ground(img, base=1180, t=0, seed=3):
    """meseta de hielo con grietas y brillos"""
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    pts = [(P(x), P(base - 26 * math.sin(x / 210 + seed) - 14 * math.sin(x / 63 + seed * 2))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts + [(P(W), P(H))], fill=(176, 214, 240, 255))
    pts2 = [(P(x), P(base + 60 - 18 * math.sin(x / 140 + seed * 3))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts2 + [(P(W), P(H))], fill=(214, 236, 252, 255))
    d.line(pts, fill=(250, 255, 255, 255), width=I(5))
    r = np.random.RandomState(seed)
    for k in range(9):
        x0 = r.rand() * W; y0 = base + 90 + r.rand() * 200
        d.line([P(x0), P(y0), P(x0 + 40), P(y0 + 12), P(x0 + 90), P(y0 + 6)], fill=(120, 170, 215, 255), width=I(3))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(6):
        x = (k * 197 + 80) % W; y = base + 40 + (k * 73) % 160
        a = int(120 + 120 * math.sin(t * 3 + k * 2))
        if a > 140: glow(d, x, y, 8, (255, 255, 255), a // 2)

def iceberg(d, x, y, s, col=(225, 244, 255)):
    pts = [(-200, 0), (-170, -120), (-110, -170), (-60, -300), (10, -260), (60, -360), (120, -230), (180, -150), (210, 0)]
    d.polygon([(P(x + a * s), P(y + b * s)) for a, b in pts], fill=col + (255,))
    sh = [(10, -260), (60, -360), (120, -230), (180, -150), (210, 0), (40, 0)]
    d.polygon([(P(x + a * s), P(y + b * s)) for a, b in sh], fill=(150, 200, 235, 255))

def penguin(d, x, y, s, t=0, ph=0):
    sw = 6 * math.sin(t * 6 + ph)
    d.ellipse([P(x - 42 * s), P(y - 120 * s), P(x + 42 * s), P(y + 10 * s)], fill=(22, 26, 38, 255))
    d.ellipse([P(x - 28 * s), P(y - 92 * s), P(x + 28 * s), P(y + 4 * s)], fill=(250, 250, 255, 255))
    d.ellipse([P(x - 30 * s), P(y - 160 * s), P(x + 30 * s), P(y - 100 * s)], fill=(22, 26, 38, 255))
    d.ellipse([P(x - 16 * s), P(y - 142 * s), P(x - 6 * s), P(y - 132 * s)], fill=WHITE + (255,))
    d.ellipse([P(x + 6 * s), P(y - 142 * s), P(x + 16 * s), P(y - 132 * s)], fill=WHITE + (255,))
    d.polygon([(P(x - 10 * s), P(y - 124 * s)), (P(x + 10 * s), P(y - 124 * s)), (P(x), P(y - 108 * s))], fill=(255, 170, 40, 255))
    d.polygon([(P(x - 40 * s), P(y - 90 * s)), (P(x - 62 * s - sw * s), P(y - 20 * s)), (P(x - 36 * s), P(y - 40 * s))], fill=(22, 26, 38, 255))
    d.polygon([(P(x + 40 * s), P(y - 90 * s)), (P(x + 62 * s + sw * s), P(y - 20 * s)), (P(x + 36 * s), P(y - 40 * s))], fill=(22, 26, 38, 255))
    d.ellipse([P(x - 30 * s), P(y + 2 * s), P(x - 4 * s), P(y + 14 * s)], fill=(255, 170, 40, 255))
    d.ellipse([P(x + 4 * s), P(y + 2 * s), P(x + 30 * s), P(y + 14 * s)], fill=(255, 170, 40, 255))

def blizzard(img, t, n=70, speed=520, a=200, seed=4, slant=0.5):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    for k in range(n):
        x0, y0, s = r.rand() * W, r.rand() * H, 0.5 + r.rand()
        y = (y0 + t * speed * s) % 1700 + 230; x = (x0 + t * speed * slant * s) % (W + 100) - 50
        rr = 2 + 3 * s
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(240, 250, 255, int(a * (0.5 + 0.5 * s) / 1.5)))

def frost(img, k):
    """escarcha que entra desde los bordes (k 0..1)"""
    if k <= 0.01: return
    key = ("frost",)
    if key not in _PB:
        w, h = 270, 480
        y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        r = np.random.RandomState(2)
        n = r.rand(h // 6, w // 6)
        n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        dist = np.maximum(np.abs(x), np.abs(y) * 0.95)
        _PB[key] = (dist + 0.25 * n)
    f = _PB[key]
    thr = 1.15 - 0.45 * k
    al = np.clip((f - thr) / 0.12, 0, 1) * 220
    arr = np.zeros(f.shape + (4,), "uint8"); arr[..., 0] = 225; arr[..., 1] = 242; arr[..., 2] = 255; arr[..., 3] = al.astype("uint8")
    im = Image.fromarray(arr, "RGBA").resize((W * K, H * K), Image.BICUBIC)
    img.alpha_composite(im)

def ice_cube(d, x, y, s, lit, t, k=0):
    col = (120, 220, 255) if lit else (70, 80, 100)
    top = tuple(min(255, int(c * 1.25)) for c in col); side = tuple(int(c * 0.7) for c in col)
    d.polygon([(P(x - 50 * s), P(y - 30 * s)), (P(x), P(y - 55 * s)), (P(x + 50 * s), P(y - 30 * s)), (P(x), P(y - 5 * s))], fill=top + (255,))
    d.polygon([(P(x - 50 * s), P(y - 30 * s)), (P(x), P(y - 5 * s)), (P(x), P(y + 55 * s)), (P(x - 50 * s), P(y + 30 * s))], fill=col + (255,))
    d.polygon([(P(x + 50 * s), P(y - 30 * s)), (P(x), P(y - 5 * s)), (P(x), P(y + 55 * s)), (P(x + 50 * s), P(y + 30 * s))], fill=side + (255,))
    if lit: d.line([P(x - 30 * s), P(y - 10 * s), P(x - 30 * s), P(y + 20 * s)], fill=(255, 255, 255, 200), width=I(5 * s))

def dune(d, base, col):
    pts = [(P(x), P(base - 90 * math.sin(x / 120) ** 2 - 30 * math.sin(x / 45))) for x in range(0, 541, 10)]
    d.polygon([(0, P(base + 400))] + pts + [(P(540), P(base + 400))], fill=col + (255,))

def tower(d, x, base, hgt, w, floors, lit_col=(255, 220, 130)):
    d.rectangle([P(x - w / 2), P(base - hgt), P(x + w / 2), P(base)], fill=(70, 84, 120, 255))
    fh = hgt / floors
    for f in range(floors):
        yy = base - (f + 0.75) * fh
        for j in range(3):
            xx = x - w / 2 + (j + 0.5) * w / 3
            on = ((f * 7 + j * 3) % 4) != 0
            d.rectangle([P(xx - w / 9), P(yy), P(xx + w / 9), P(yy + fh * 0.45)], fill=(lit_col + (235,)) if on else (36, 42, 64, 255))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        polar_bg(img, t, 1.0)
        ice_ground(img, 1180, t)
        d = ImageDraw.Draw(img, "RGBA")
        iceberg(d, 300, 1185, 1.25 + 0.03 * math.sin(t))
        iceberg(d, 860, 1190, 0.8, col=(210, 236, 252))
        for k, (px, ph) in enumerate(((560, 0), (650, 1.4), (740, 2.6))):
            penguin(d, px, 1250 + 8 * k, 0.9 - 0.12 * k, t, ph)
        blizzard(img, t, 80, 600, 220, slant=0.7)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "5 DATOS DE LA ANTÁRTIDA", 66, ICE, stroke=8)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.2, face=AUR, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡Y SON REALES!", 540, 700, t, en(0) - 0.8, size=80, rot=-5, face=CORAL)
    elif i == 1:
        polar_bg(img, t, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        # mitad izquierda: Sahara
        sl = layer(); ds = ImageDraw.Draw(sl, "RGBA")
        ds.rectangle([0, P(560), P(536), P(1340)], fill=(255, 196, 120, 255))
        glow(ds, 100, 720, 50, (255, 240, 180), 180)
        ds.ellipse([P(60), P(680), P(140), P(760)], fill=(255, 248, 200, 255))
        dune(ds, 1080, (226, 160, 80)); dune(ds, 1180, (200, 130, 60))
        img.alpha_composite(sl)
        # mitad derecha: Antártida
        rl = layer(); dr = ImageDraw.Draw(rl, "RGBA")
        dr.rectangle([P(544), P(560), P(W), P(1340)], fill=(30, 70, 110, 255))
        pts = [(P(x), P(1060 - 40 * math.sin(x / 90))) for x in range(544, W + 10, 10)]
        dr.polygon([(P(544), P(1340))] + pts + [(P(W), P(1340))], fill=(215, 238, 252, 255))
        penguin(dr, 800, 1200, 0.8, t)
        img.alpha_composite(rl)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(540), P(560), P(540), P(1340)], fill=WHITE + (255,), width=I(8))
        g = eo(clamp((u - 0.4) / 1.2))
        for x0, lab, val, fr, col in ((270, "SAHARA", "9 M km²", 9 / 14, (200, 120, 40)), (810, "ANTÁRTIDA", "14 M km²", 1.0, AUR)):
            text(d, (x0, 610), lab, 46, WHITE, stroke=7)
            hh = 300 * fr * g
            d.rounded_rectangle([P(x0 - 80), P(1040 - hh), P(x0 + 80), P(1040)], P(18), fill=col + (255,), outline=WHITE + (255,), width=I(4))
            if g > 0.6: text(d, (x0, 1040 - hh - 44), val, 46, WHITE, stroke=7)
        # gota tachada (no llueve)
        if u > 1.4:
            a = clamp((u - 1.4) / 0.3)
            d.ellipse([P(860), P(1250), P(940), P(1330)], fill=(80, 170, 255, int(255 * a)))
            d.line([P(850), P(1250), P(950), P(1335)], fill=CORAL + (int(255 * a),), width=I(10))
        num_badge(img, 1, t, st(1) - 0.1)
        if u > en(1) - st(1) - 1.0: stamp(img, "¡UN DESIERTO DE HIELO!", 540, 520, t, en(1) - 1.0, size=56, rot=-4, face=CORAL)
    elif i == 2:
        polar_bg(img, t, 0.7)
        ice_ground(img, 1220, t, seed=5)
        blizzard(img, t, 110, 820, 230, seed=7, slant=1.2)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.2) / 2.6))
        glow(d, 360, 860, 200, (120, 200, 255), 70)
        thermo(d, 330, 900, 0.95 - 0.85 * k, "", (90, 190, 255))
        counter(d, lambda v: f"{-v:.1f} °C".replace("-0.0", "0.0"), 720, 820, t, st(2) + 0.2, 2.6, 104, ICE, 89.2)
        if u > 1.0: pill(img, 720, 960, "CONGELADOR: -18 °C", 40, t, st(2) + 1.0, face=(60, 80, 120), fg=WHITE)
        if u > 2.2: pill(img, 720, 1080, "VOSTOK · 1983", 40, t, st(2) + 2.2, face=AURV, fg=WHITE)
        frost(img, k)
        num_badge(img, 2, t, st(2) - 0.1)
        if u > en(2) - st(2) - 1.1: stamp(img, "¡RÉCORD MUNDIAL!", 540, 600, t, en(2) - 1.1, size=72, rot=5, face=CORAL)
    elif i == 3:
        polar_bg(img, t, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        g = eo(clamp((u - 0.1) / 1.8))
        top, bot = 560, 1340
        # bloque de hielo en corte (crece hacia abajo)
        hh = (bot - top) * g
        il = layer(); di = ImageDraw.Draw(il, "RGBA")
        di.rectangle([P(80), P(top), P(1000), P(top + hh)], fill=(170, 220, 250, 255))
        for k in range(14):
            yy = top + (k + 1) * (bot - top) / 15
            if yy < top + hh: di.line([P(80), P(yy), P(1000), P(yy + 6 * math.sin(k))], fill=(130, 190, 235, 255), width=I(3))
        di.rectangle([P(80), P(top), P(1000), P(top + 16)], fill=(250, 255, 255, 255))
        img.alpha_composite(il)
        d = ImageDraw.Draw(img, "RGBA")
        # rascacielos tipo Burj (828 m) en la escala: 4,776 m = 780 px -> 828 m = 135 px
        bh = 780 * 828 / 4776
        if u > 1.6:
            n = min(6, int((u - 1.6) / 0.25) + 1)
            for k in range(n):
                yb = top + 780 - k * bh
                d.polygon([(P(780 - 40), P(yb)), (P(780 + 40), P(yb)), (P(780 + 8), P(yb - bh + 10)), (P(780), P(yb - bh)), (P(780 - 8), P(yb - bh + 10))], fill=(70, 84, 120, 255), outline=YEL + (255,))
            text(d, (780, top + 780 + 34), f"x{n}", 40, YEL, stroke=5) if top + 780 + 34 < 1370 else None
        # regla
        d.line([P(150), P(top), P(150), P(top + hh)], fill=CORAL + (255,), width=I(8))
        d.polygon([(P(150), P(top + hh + 4)), (P(130), P(top + hh - 30)), (P(170), P(top + hh - 30))], fill=CORAL + (255,))
        counter(d, lambda v: f"{int(v):,} M".replace(",", ","), 420, 760, t, st(3) + 0.1, 1.8, 104, INK, 4776)
        if u > 1.9: pill(img, 420, 900, "≈ 6 BURJ KHALIFA", 44, t, st(3) + 1.9, face=CORAL, fg=WHITE)
        penguin(d, 900, top + 4, 0.55, t)
        num_badge(img, 3, t, st(3) - 0.1)
    elif i == 4:
        polar_bg(img, t, 1.0, warm=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 860, 330, AUR, 45)
        for k in range(10):
            row, col = divmod(k, 5)
            x = 180 + col * 180; y = 760 + row * 230
            a = back((u - 0.2 - k * 0.12) / 0.35)
            if a <= 0.01: continue
            lit = k < 9 and u > 1.0 + k * 0.1
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            if lit: glow(dl, x, y, 60, (120, 220, 255), 90)
            ice_cube(dl, x, y, 1.15, lit, t)
            place(img, lay, x, y, a)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)} %", 540, 560, t, st(4) + 0.9, 1.6, 120, AUR, 90)
        if u > 2.2:
            text(d, (900, 1110), "RESTO DEL", 30, WHITE, stroke=4); text(d, (900, 1145), "MUNDO", 30, WHITE, stroke=4)
        if u > 2.0: pill(img, 540, 1270, "DE TODO EL HIELO DEL PLANETA", 44, t, st(4) + 2.0, face=ICE, fg=INK)
        num_badge(img, 4, t, st(4) - 0.1)
    elif i == 5:
        polar_bg(img, t, 0.3, warm=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        base = 1330
        # ciudad: torre de 20 pisos al centro (60 m = 600 px -> 10 px/m)
        for bx, hg, w, fl in ((150, 300, 130, 10), (300, 420, 120, 14), (900, 360, 140, 12), (1010, 260, 110, 9)):
            tower(d, bx, base, hg, w, fl)
        tower(d, 600, base, 600, 170, 20, lit_col=(255, 236, 160))
        text(d, (600, base - 630), "20 PISOS", 38, YEL, stroke=5)
        k = eo(clamp((u - 0.4) / 3.4))
        lvl = base - 580 * k
        wl = layer(); dw = ImageDraw.Draw(wl, "RGBA")
        pts = [(P(x), P(lvl + 10 * math.sin(x / 60 + t * 3))) for x in range(0, W + 10, 10)]
        dw.polygon(pts + [(P(W), P(base + 60)), (0, P(base + 60))], fill=(40, 140, 220, 175))
        dw.line(pts, fill=(210, 245, 255, 240), width=I(7))
        img.alpha_composite(wl)
        d = ImageDraw.Draw(img, "RGBA")
        if k > 0.05:
            d.line([P(820), P(base), P(820), P(lvl)], fill=CORAL + (255,), width=I(6))
            d.polygon([(P(820), P(lvl - 4)), (P(800), P(lvl + 28)), (P(840), P(lvl + 28))], fill=CORAL + (255,))
            text(d, (900, lvl - 50), f"+{int(58 * k)} M", 64, WHITE, stroke=7)
        num_badge(img, 5, t, st(5) - 0.1)
        if u > en(5) - st(5) - 1.4: stamp(img, "¡LA CIUDAD BAJO EL AGUA!", 540, 590, t, en(5) - 1.4, size=54, rot=-4, face=CORAL)
    elif i == 6:
        polar_bg(img, t, 1.0)
        ice_ground(img, 1200, t, seed=8)
        blizzard(img, t, 60, 500, 180, seed=9, slant=0.8)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "¿CUÁNTOS MINUTOS", 84, ICE, stroke=9)
        text(d, (540, 430), "AGUANTARÍAS?", 92, YEL, stroke=9)
        shiver = 6 * math.sin(t * 40)
        figure(img, 360 + shiver, 1060, 1.0, col=(60, 130, 230), arms=0.15)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(5):
            glow(d, 330 + k * 15, 850 - k * 18 - (t * 40) % 30, 10, (255, 255, 255), 90)
        clockf(d, 760, 840, 130, t * 5, col=ICE)
        pill(img, 760, 1040, "A -89 °C", 52, t, st(6) + 0.4, face=(90, 190, 255), fg=INK)
        frost(img, 0.55)
        if t < en(6) - 1.5: pill(img, 540, 1250, "DIME EL NÚMERO 👇".replace(" 👇", ""), 58, t, st(6) + 0.8, face=AUR, fg=INK)
        else: pill(img, 540, 1250, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, en(1) - 1.0, en(2) - 1.1, st(3) + 1.9, st(4) + 2.5, en(5) - 1.4]
