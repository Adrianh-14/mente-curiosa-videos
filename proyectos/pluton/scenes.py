# PLUTÓN — "Supongamos que…" Parte 1 (se ejecuta dentro de engine/viral.py)
# Paleta: crepúsculo de Plutón — índigo profundo a malva y durazno, hielo crema y rosado, acentos durazno y lila
PEACH = (255, 178, 128); ROSE = (255, 120, 150); CREAM = (250, 236, 214); LILAC = (196, 170, 255)
ICEB = (200, 225, 255); HAZE = (120, 170, 255); RUST = (170, 90, 60); NAVY = (8, 8, 30)

def _ptex(w=512, h=256):
    r = np.random.RandomState(21)
    n = np.asarray(Image.fromarray((r.rand(32, 64) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    n2 = np.asarray(Image.fromarray((r.rand(64, 128) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    col = np.stack([200 + 40 * n + 10 * n2, 165 + 40 * n + 10 * n2, 130 + 30 * n], -1)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # región oscura rojiza (Cthulhu) en el ecuador
    dark = np.exp(-(((yy - h * 0.58) / (h * 0.09)) ** 2)) * (0.5 + 0.5 * np.sin(xx / w * 2 * math.pi * 2 + 1))
    col = col * (1 - dark[..., None] * 0.55) + np.array([110, 50, 35.0]) * dark[..., None] * 0.55
    # corazón claro (Tombaugh Regio)
    cx, cy = w * 0.5, h * 0.52
    X = (xx - cx) / (w * 0.07); Y = -(yy - cy) / (h * 0.16)
    heart = (X ** 2 + (Y - np.sqrt(np.abs(X)) * 0.8) ** 2) < 1.3
    col[heart] = col[heart] * 0.2 + np.array([252, 244, 232.0]) * 0.8
    return np.clip(col, 0, 255)
TEX["pluton"] = _ptex()

_PB = {}
def dusk(img, t, seed=1, horizon=0.62, dark=0.0):
    key = (seed, horizon)
    if key not in _PB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([6, 4, 24.0]); mid = np.array([46, 22, 72.0]); low = np.array([150, 80, 110.0])
        k1 = np.clip(y / horizon, 0, 1)[..., None]
        arr = top * (1 - k1) + mid * k1 + 0 * x[..., None]
        g = np.exp(-(((y - horizon) * 6) ** 2))[..., None] * np.exp(-((x * 0.6) ** 2))[..., None]
        arr = arr + g * (low - mid) * 0.9
        hz = np.exp(-(((y - horizon + 0.03) * 22) ** 2))[..., None]
        arr = arr + hz * np.array([40, 70, 140.0])  # bruma azul de Plutón
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(sl)
        r = np.random.RandomState(60 + seed)
        for k in range(320):
            sx, sy = r.rand() * W * K, r.rand() * H * K * horizon * 0.95; m = r.rand() ** 4; rad = 1.2 + 4 * m
            tint = [(255, 255, 255), (255, 220, 200), (210, 200, 255)][k % 3]
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (int(90 + 150 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _PB[key] = im
    img.paste(_PB[key], (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))

def ground(img, y0=1150, lit=1.0, seed=2):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(seed)
    pts = [(P(-10), P(H))]
    for k in range(0, 1120, 40):
        pts.append((P(k), P(y0 + 18 * math.sin(k * 0.011 + seed) + 10 * math.sin(k * 0.05))))
    pts.append((P(1120), P(H)))
    d.polygon(pts, fill=tuple(int(v * lit) for v in (205, 170, 160)) + (255,))
    d.line(pts[1:-1], fill=tuple(int(v * lit) for v in (255, 236, 225)) + (255,), width=I(5))
    for k in range(9):  # grietas poligonales del hielo de nitrógeno
        x = r.rand() * 1080; y = y0 + 60 + r.rand() * 140
        d.line([P(x - 60), P(y), P(x), P(y + 18), P(x + 70), P(y - 6)], fill=tuple(int(v * lit) for v in (150, 115, 120)) + (200,), width=I(4))
    img.alpha_composite(lay)

def ice_mountains(img, y0, lit=1.0):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    for (x, h, w) in ((150, 380, 260), (420, 520, 330), (720, 440, 300), (960, 330, 240)):
        c = tuple(int(v * lit) for v in (180, 200, 235))
        d.polygon([(P(x - w), P(y0)), (P(x), P(y0 - h)), (P(x + w), P(y0))], fill=c + (255,))
        d.polygon([(P(x), P(y0 - h)), (P(x + w), P(y0)), (P(x + w * 0.25), P(y0))], fill=tuple(int(v * lit) for v in (120, 130, 190)) + (255,))
        d.polygon([(P(x), P(y0 - h)), (P(x - w * 0.28), P(y0 - h * 0.7)), (P(x + w * 0.1), P(y0 - h * 0.66)), (P(x + w * 0.26), P(y0 - h * 0.72))], fill=(250, 252, 255, 255))
    img.alpha_composite(lay)

def put_pluton(img, cx, cy, R, rot, light=(-0.6, -0.3, 0.75)):
    put_sphere(img, cx, cy, R, rot, "pluton", light=light, atmo=(130, 170, 255))

def tiny_sun(d, x, y, r=16, a=255):
    glow(d, x, y, r * 2.6, PEACH, int(200 * a / 255))
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 248, 230, a))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        dusk(img, t, 1, horizon=0.9)
        put_pluton(img, 540, 830, 300 + 22 * eo(clamp(u / 3)), 3.1 + t * 0.12)
        d = ImageDraw.Draw(img, "RGBA")
        astronaut(img, 860 + 25 * math.sin(t * 1.1), 1150 - 15 * math.sin(t * 1.6), 0.4, rot=16 + 6 * math.sin(t), arms=0.8, legs=0.4)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, PEACH, stroke=8)
        pill(img, 540, 440, "PARTE 1 · PLUTÓN", 46, t, 0.2, face=LILAC)
        stamp(img, "¡EL MUNDO HELADO!", 540, 1250, t, en(0) - 0.8, size=78, face=ROSE)
    elif i == 1:
        dusk(img, t, 2, horizon=0.95)
        tiny_sun(d, 120, 820, 34)
        text(d, (120, 900), "SOL", 44, PEACH)
        put_pluton(img, 900, 820, 110, -1.2 + t * 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.15) / 2.3))
        x0, x1 = 160, 780
        d.line([P(x0), P(820), P(x1), P(820)], fill=PEACH + (60,), width=I(3))
        for j in range(6):
            kk = clamp(k - j * 0.02); x = x0 + (x1 - x0) * kk
            glow(d, x, 820, 20 - j * 2.5, PEACH, 210 - j * 30)
        x = x0 + (x1 - x0) * k
        d.ellipse([P(x - 9), P(811), P(x + 9), P(829)], fill=(255, 250, 230, 255))
        mins = int(330 * k)
        timechip(img, f"{mins // 60} h {mins % 60:02d} min", t, st(1) + 0.05, y=1150, col=PEACH)
        pill(img, 540, 420, "5,900 MILLONES DE KM", 50, t, st(1) + 0.3, face=LILAC)
    elif i == 2:
        dusk(img, t, 3)
        tiny_sun(d, 920, 680, 12)
        ground(img, 1180)
        d = ImageDraw.Draw(img, "RGBA")
        k = clamp((u - 0.3) / 2.4)
        jy = 1080 - 520 * math.sin(math.pi * k)
        jx = 300 + 420 * k
        for j in range(1, 6):  # estela del salto
            kj = clamp(k - j * 0.05)
            glow(d, 300 + 420 * kj, 1080 - 520 * math.sin(math.pi * kj), 26 - 3 * j, LILAC, 120 - 18 * j)
        astronaut(img, jx, jy, 0.5, rot=-20 + 40 * k, arms=0.9, legs=0.5 + 0.4 * math.sin(math.pi * k))
        d = ImageDraw.Draw(img, "RGBA")
        kg = 70 - (70 - 4.4) * eo(clamp((u - 0.2) / 2.0))
        text(d, (540, 420), f"70 KG → {kg:.1f} KG", 84, CREAM, stroke=8)
        stamp(img, "¡16 VECES MENOS!", 540, 1300, t, st(2) + 2.2, size=80, face=ROSE)
    elif i == 3:
        dusk(img, t, 4)
        # las estrellas giran (el tiempo pasa) mientras Caronte no se mueve
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(5)
        ang = u * 0.35
        for k in range(70):
            rr = 150 + r.rand() * 700; a0 = r.rand() * 6.28
            for s in range(5):
                aa = a0 + ang - s * 0.02
                x = 540 + math.cos(aa) * rr; y = 1180 + math.sin(aa) * rr * 0.9
                if y < 1150: dl.ellipse([P(x - 3), P(y - 3), P(x + 3), P(y + 3)], fill=(255, 240, 230, 200 - 35 * s))
        img.alpha_composite(lay)
        put_sphere(img, 540, 650, 190, 0.4, "moon", light=(-0.5, -0.2, 0.8), atmo=(180, 180, 200))
        ground(img, 1170, seed=4)
        d = ImageDraw.Draw(img, "RGBA")
        astronaut(img, 300, 1090, 0.45, rot=-6, arms=0.3, legs=0.1)
        d = ImageDraw.Draw(img, "RGBA")
        hrs = int(153 * eo(clamp(u / 3.8)))
        timechip(img, f"PASAN {hrs} HORAS", t, st(3) + 0.1, y=410, col=LILAC)
        pill(img, 540, 900, "CARONTE", 50, t, st(3) + 0.5, face=CREAM)
        stamp(img, "¡NUNCA SE MUEVE!", 540, 1300, t, st(3) + 3.0, size=80, face=ROSE)
    elif i == 4:
        k = eo(clamp((u - 0.2) / 3.0))
        dusk(img, t, 5)
        ice_mountains(img, 1160)
        ground(img, 1160, seed=6)
        img.alpha_composite(Image.new("RGBA", img.size, (140, 190, 255, int(45 * k))))
        d = ImageDraw.Draw(img, "RGBA")
        r2 = np.random.RandomState(9)
        for j in range(40):  # cristales de nitrógeno cayendo
            x = (r2.rand() * W + 25 * math.sin(t + j)) % W; y = 250 + (r2.rand() * 1100 + t * 70 * (0.5 + r2.rand())) % 1100
            d.ellipse([P(x - 4), P(y - 4), P(x + 4), P(y + 4)], fill=(235, 245, 255, 210))
        thermo(d, 200, 700, max(0.05, 1 - k * 0.95), f"{int(15 - 247 * k)} °C", ICEB)
        pill(img, 540, 420, "MONTAÑAS DE HIELO DE AGUA", 44, t, st(4) + 1.6, face=LILAC)
        stamp(img, "HIELO DURO COMO ROCA", 540, 1300, t, st(4) + 3.0, size=70, face=ROSE)
    elif i == 5:
        dusk(img, t, 6, horizon=0.98, dark=0.2)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, a_, b_ = 540, 820, 420, 300
        d.ellipse([P(cx - a_), P(cy - b_), P(cx + a_), P(cy + b_)], outline=LILAC + (110,), width=I(4))
        tiny_sun(d, cx - 120, cy, 30)
        prog = 0.39 * eo(clamp((u - 0.4) / 3.6))  # 1930 → 2026 = 96 de 248 años
        th0 = math.pi
        pts = [(P(cx + a_ * math.cos(th0 + 2 * math.pi * s * prog / 40)), P(cy + b_ * math.sin(th0 + 2 * math.pi * s * prog / 40))) for s in range(41)]
        if prog > 0.005: d.line(pts, fill=PEACH + (255,), width=I(10))
        pa = th0 + 2 * math.pi * prog
        px, py = cx + a_ * math.cos(pa), cy + b_ * math.sin(pa)
        put_pluton(img, px, py, 46, t * 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (cx - a_, cy - 70), "1930", 46, CREAM)
        yr = 1930 + int(96 * prog / 0.39)
        text(d, (540, 410), f"AÑO {yr}", 110, PEACH, stroke=8)
        text(d, (540, 520), "1 AÑO = 248 AÑOS", 56, LILAC)
        stamp(img, "¡NI UNA VUELTA!", 540, 1290, t, st(5) + 4.2, size=86, face=ROSE)
    elif i == 6:
        dusk(img, t, 7, horizon=0.75)
        put_pluton(img, 540, 1010, 190, 3.1 + t * 0.12)
        d = ImageDraw.Draw(img, "RGBA")
        # pastel con signo de pregunta
        bx, by = 540, 700
        d.rounded_rectangle([P(bx - 130), P(by - 40), P(bx + 130), P(by + 70)], P(20), fill=ROSE + (255,))
        d.rounded_rectangle([P(bx - 130), P(by - 40), P(bx + 130), P(by - 5)], P(16), fill=CREAM + (255,))
        d.rectangle([P(bx - 6), P(by - 110), P(bx + 6), P(by - 40)], fill=LILAC + (255,))
        glow(d, bx, by - 125, 22 + 4 * math.sin(t * 9), PEACH, 230)
        text(d, (bx, by + 25), "?", 70, WHITE)
        pill(img, 540, 400, "¿CUÁNTOS AÑOS DE PLUTÓN", 50, t, st(6) + 0.1, face=PEACH)
        pill(img, 540, 500, "TIENES TÚ? DIME EL NÚMERO", 44, t, st(6) + 0.5, face=LILAC)
        if t > en(6) - 1.5: pill(img, 540, 1290, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.5, face=ROSE, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.4, st(2) + 2.2, st(3) + 3.0, st(4) + 3.0, st(5) + 4.2]
