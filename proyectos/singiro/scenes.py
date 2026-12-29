# SIN GIRO — "¿Qué pasaría si…?" la Tierra dejara de girar (se ejecuta dentro de engine/viral.py)
# Paleta: atardecer ámbar/ocre con cielo azul petróleo, acentos turquesa y rojo freno
# (distinta de la medianoche ciruela/malva de sinluna)
AMBER = (255, 170, 60); OCHRE = (214, 140, 70); TEAL = (40, 200, 200); BRAKE = (240, 60, 50)
SANDC = (226, 178, 110); DEEP = (12, 30, 48); CREAM = (255, 240, 214); OCEAN = (30, 110, 190)

_BG = {}
def dusk_bg(img, dark=0.0):
    key = round(dark, 2)
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([10, 26, 44.0]); mid = np.array([40, 70, 96.0]); hor = np.array([240, 140, 60.0])
        f1 = np.clip(y / 0.55, 0, 1); f2 = np.clip((y - 0.45) / 0.3, 0, 1)
        arr = top * (1 - f1)[..., None] + mid * f1[..., None]
        arr = arr * (1 - f2)[..., None] + hor * f2[..., None]
        sunb = np.exp(-((x * 1.4) ** 2 + ((y - 0.72) * 4) ** 2))[..., None] * np.array([120, 70, 20.0])
        arr = arr + sunb
        r = np.random.RandomState(31); stl = np.zeros((h, w))
        for k in range(160):
            sx, sy = int(r.rand() * w), int(r.rand() * h * 0.4); stl[sy, sx] = 0.2 + 0.6 * r.rand()
        arr = arr + stl[..., None] * np.array([255, 245, 230.0]) * (1 - np.clip(y / 0.4, 0, 1))[..., None]
        arr = arr * (1 - 0.7 * dark)
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

def spin_arrows(d, cx, cy, R, t, a=220, col=TEAL, speed=3.0):
    for k in range(3):
        a0 = (t * speed * 57 + k * 120) % 360
        d.arc([P(cx - R), P(cy - R * 0.32), P(cx + R), P(cy + R * 0.32)], a0, a0 + 70, fill=col + (a,), width=I(12))
        ang = math.radians(a0 + 70)
        hx, hy = cx + R * math.cos(ang), cy + R * 0.32 * math.sin(ang)
        d.ellipse([P(hx - 14), P(hy - 14), P(hx + 14), P(hy + 14)], fill=col + (a,))

def ground(img, y0, t, dark=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    c = tuple(int(v * (1 - 0.5 * dark)) for v in SANDC)
    dl.rectangle([0, P(y0), P(W), P(1380)], fill=c + (255,))
    dl.rectangle([0, P(y0), P(W), P(y0 + 14)], fill=(255, 210, 150, 255))
    r = np.random.RandomState(6)
    for k in range(50):
        sx, sy = r.rand() * W, y0 + 30 + r.rand() * (1370 - y0 - 30)
        dl.ellipse([P(sx - 4), P(sy - 3), P(sx + 4), P(sy + 3)], fill=tuple(int(v * 0.82) for v in c) + (255,))
    img.alpha_composite(lay)

def ocean_globe(img, cx, cy, R, k, t):
    """k=0 Tierra normal, k=1 océanos en los polos y un continente en el ecuador"""
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    dl.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=(196, 150, 86, 255))
    cap = R * (0.25 + 0.55 * k)
    for sy in (-1, 1):
        yy = cy + sy * R
        dl.ellipse([P(cx - R * 1.3), P(yy - cap * 1.25), P(cx + R * 1.3), P(yy + cap * 1.25)], fill=OCEAN + (255,))
    r = np.random.RandomState(8)
    for j in range(26):
        px = cx + (r.rand() - 0.5) * 1.6 * R; py = cy + (r.rand() - 0.5) * 0.5 * R * (1 - 0.3 * k)
        rr = R * (0.04 + 0.06 * r.rand())
        dl.ellipse([P(px - rr), P(py - rr * 0.7), P(px + rr), P(py + rr * 0.7)], fill=(120, 150, 70, 255))
    mask = Image.new("L", lay.size, 0); ImageDraw.Draw(mask).ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(mask))))
    # sombreado
    sh = layer(); ds = ImageDraw.Draw(sh, "RGBA")
    for j in range(10):
        rr = R * (1 - j * 0.04)
        ds.ellipse([P(cx - rr + R * 0.25 * j / 10), P(cy - rr), P(cx + rr), P(cy + rr)], fill=(0, 0, 0, 0))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], outline=(160, 220, 255, 200), width=I(6))

def bar(d, x, y, w, label, val, col, frac):
    d.rounded_rectangle([P(x), P(y - 45), P(x + w), P(y + 45)], P(45), fill=(0, 0, 0, 120))
    if frac > 0.01:
        d.rounded_rectangle([P(x), P(y - 45), P(x + max(90, w * frac)), P(y + 45)], P(45), fill=col + (255,))
    text(d, (x, y - 85), label, 46, CREAM, anchor="lm", stroke=6)
    if frac * w > 240: text(d, (x + w * frac - 24, y), val, 50, INK, anchor="rm", stroke=0)

def sun_disc(d, x, y, r, t):
    glow(d, x, y, r, (255, 190, 70), 170, 9)
    for k in range(12):
        a = k * math.pi / 6 + t * 0.6
        d.line([P(x + math.cos(a) * r * 1.15), P(y + math.sin(a) * r * 1.15), P(x + math.cos(a) * r * 1.45), P(y + math.sin(a) * r * 1.45)], fill=(255, 210, 90, 255), width=I(10))
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 214, 100, 255))

def crescent(d, x, y, r, bgc):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(235, 235, 250, 255))
    d.ellipse([P(x - r + r * 0.55), P(y - r - r * 0.1), P(x + r + r * 0.55), P(y + r - r * 0.1)], fill=bgc + (255,))

def card(img, x, y, w, h, title, col, face, t, t0, icon):
    a = back((t - t0) / 0.4)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2 + 12), P(x + w / 2), P(y + h / 2 + 12)], P(40), fill=(0, 0, 0, 140))
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)], P(40), fill=face + (255,), outline=col + (255,), width=I(7))
    icon(lay, d)
    text(d, (x, y + h / 2 - 70), title, 54, col, stroke=6)
    place(img, lay, x, y, a)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        dusk_bg(img, 0.2)
        tb = en(0) - 0.9
        rot = t * 2.4 if t < tb else tb * 2.4 + 0.25 * (1 - math.exp(-(t - tb) * 8))
        sh = 0 if t < tb else 14 * math.exp(-(t - tb) * 6) * math.sin(t * 70)
        d = ImageDraw.Draw(img, "RGBA")
        if t < tb: spin_arrows(d, 540 + sh, 820, 400, t, speed=4)
        put_sphere(img, 540 + sh, 820, 330, rot, "earth", atmo=(120, 200, 255))
        d = ImageDraw.Draw(img, "RGBA")
        if t < tb:
            speedlines(d, t, n=10, col=(200, 240, 255), a=90)
        else:
            for k in range(6):
                yy = 560 + k * 100
                d.line([P(120), P(yy), P(220), P(yy)], fill=BRAKE + (255,), width=I(12))
                d.line([P(860), P(yy), P(960), P(yy)], fill=BRAKE + (255,), width=I(12))
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, CREAM, stroke=8)
        pill(img, 540, 420, "LA TIERRA DEJARA DE GIRAR", 54, t, 0.0, face=AMBER, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡FRENÓ DE GOLPE!", 540, 1240, t, en(0) - 0.8, size=78, rot=-5, face=BRAKE)
    elif i == 1:
        dusk_bg(img, 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, R = 540, 800, 300
        spin_arrows(d, cx, cy, 380, t, speed=2.5)
        put_sphere(img, cx, cy, R, t * 1.2, "earth", atmo=(120, 200, 255))
        d = ImageDraw.Draw(img, "RGBA")
        d.arc([P(cx - R), P(cy - 30), P(cx + R), P(cy + 30)], 0, 180, fill=AMBER + (255,), width=I(8))
        pill(img, 540, 1110, "EN EL ECUADOR", 44, t, st(1) + 0.3, face=TEAL, fg=INK)
        counter(d, lambda v: f"{int(v):,} km/h", 540, 1240, t, st(1) + 0.4, 1.6, 120, AMBER, 1670)
        if u > 0.2: text(d, (540, 330), "TÚ AHORA MISMO", 70, CREAM, stroke=8)
        if u > 3.2: stamp(img, "¡Y NO LO SIENTES!", 540, 450, t, st(1) + 3.2, size=62, rot=4, face=BRAKE)
    elif i == 2:
        dusk_bg(img, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        sun_disc(d, 860, 900, 70, t)
        ground(img, 1060, t)
        d = ImageDraw.Draw(img, "RGBA")
        tb = 1.7
        fly = max(0.0, u - tb)
        def fx(x0, sp): return x0 + sp * fly * fly * 260 + sp * fly * 160
        house(d, 210, 1060, 1.6)
        # objetos que salen volando al este (derecha)
        tree(d, 420, 1060, 1.3, bend=min(1.0, fly * 2))
        if fly > 0: speedlines(d, t, n=22, col=(255, 255, 255), dirx=1, a=170)
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        car(dl, fx(640, 1.0), 1040 - fly * 120, 1.3, col=(60, 160, 255))
        place(img, lay, fx(640, 1.0), 1000, 1.0, -fly * 90)
        figure(img, fx(860, 1.3), 980 - fly * 200, 0.9, rot=-fly * 220, col=BRAKE, arms=1.0 if fly > 0 else 0.0, legs=0.6 if fly > 0 else 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        # brújula: ESTE →
        pill(img, 500, 330, "HACIA EL ESTE", 56, t, st(2) + 0.2, face=CREAM, fg=INK)
        if u > 0.2:
            d.line([P(790), P(330), P(900), P(330)], fill=CREAM + (255,), width=I(14))
            d.polygon([(P(895), P(300)), (P(895), P(360)), (P(945), P(330))], fill=CREAM + (255,))
        if u < tb: text(d, (540, 520), "FRENA EN SECO…", 76, CREAM, stroke=8)
        if u > tb + 0.2: stamp(img, "¡DISPARADO!", 540, 560, t, st(2) + tb + 0.2, size=84, rot=-4, face=BRAKE)
        if u > 2.6: pill(img, 540, 1260, "TODO LO QUE NO ESTÉ ANCLADO", 44, t, st(2) + 2.6, face=AMBER, fg=INK)
    elif i == 3:
        dusk_bg(img, 0.45)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t * 1.6, n=34, col=(190, 235, 255), dirx=1, a=140)
        # tornado estilizado
        tx, ty = 270, 680
        for k in range(14):
            yy = ty - 240 + k * 34; ww = 150 - k * 9
            sw = 22 * math.sin(t * 6 + k * 0.6)
            d.ellipse([P(tx + sw - ww), P(yy - 14), P(tx + sw + ww), P(yy + 14)], outline=(220, 220, 230, 230), width=I(8))
        text(d, (tx, ty + 250), "TORNADO RÉCORD", 36, CREAM, stroke=5)
        # viento global
        for k in range(5):
            yy = 560 + k * 80
            pts = [(P(x), P(yy + 22 * math.sin(x / 60 - t * 9 + k))) for x in range(500, 1010, 12)]
            d.line(pts, fill=TEAL + (230,), width=I(10))
        text(d, (760, 960), "VIENTO SIN GIRO", 40, TEAL, stroke=5)
        f1 = eo(clamp((u - 0.6) / 0.8)); f2 = eo(clamp((u - 1.6) / 1.2))
        bar(d, 110, 1140, 860, "TORNADO", "512 km/h", CREAM, 0.31 * f1)
        bar(d, 110, 1310, 860, "VIENTO", "1,670 km/h", TEAL, 1.0 * f2)
        pill(img, 540, 330, "EL AIRE SIGUE GIRANDO", 54, t, st(3) + 0.2, face=TEAL, fg=INK)
        if u > 3.2: stamp(img, "¡3 VECES MÁS!", 540, 460, t, st(3) + 3.2, size=72, rot=5, face=BRAKE)
    elif i == 4:
        dusk_bg(img, 0.55)
        k = eo(clamp((u - 0.5) / 2.4))
        if k < 0.5:
            put_sphere(img, 540, 800, 340, t * 0.2, "earth", atmo=(120, 200, 255))
            ocean_globe_a = clamp(k * 2)
            if ocean_globe_a > 0.02:
                tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ocean_globe(tmp, 540, 800, 340, k, t)
                tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * ocean_globe_a)))
                img.alpha_composite(tmp)
        else:
            ocean_globe(img, 540, 800, 340, k, t)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 1.0:
            for sy in (-1, 1):
                ax = 540; y0 = 800 + sy * 60; y1 = 800 + sy * 250
                d.line([P(ax - 200), P(y0), P(ax - 200), P(y1)], fill=CREAM + (230,), width=I(10))
                d.polygon([(P(ax - 222), P(y1)), (P(ax - 178), P(y1)), (P(ax - 200), P(y1 + sy * 36))], fill=CREAM + (230,))
                d.line([P(ax + 200), P(y0), P(ax + 200), P(y1)], fill=CREAM + (230,), width=I(10))
                d.polygon([(P(ax + 178), P(y1)), (P(ax + 222), P(y1)), (P(ax + 200), P(y1 + sy * 36))], fill=CREAM + (230,))
        pill(img, 540, 330, "OCÉANOS A LOS POLOS", 54, t, st(4) + 0.3, face=(120, 190, 255), fg=INK)
        if u > 2.6: pill(img, 540, 1210, "1 CONTINENTE EN EL ECUADOR", 46, t, st(4) + 2.6, face=AMBER, fg=INK)
        if u > 3.2: stamp(img, "¡SUPERCONTINENTE!", 540, 450, t, st(4) + 3.2, size=64, rot=-4, face=OCHRE)
    elif i == 5:
        dusk_bg(img, 0.0)
        # mitad sol / mitad noche
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rectangle([0, P(250), P(540), P(1360)], fill=(255, 196, 110, 255))
        dl.rectangle([P(540), P(250), P(W), P(1360)], fill=(10, 16, 40, 255))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        r = np.random.RandomState(12)
        for k in range(50):
            sx, sy = 560 + r.rand() * 500, 270 + r.rand() * 1060
            a = int(120 + 120 * math.sin(t * 3 + k))
            d.ellipse([P(sx - 3), P(sy - 3), P(sx + 3), P(sy + 3)], fill=(255, 255, 255, a))
        sun_disc(d, 270, 640, 110, t)
        crescent(d, 810, 640, 105, (10, 16, 40))
        text(d, (270, 900), "6 MESES", 76, INK, stroke=0)
        text(d, (270, 980), "DE SOL", 56, INK, stroke=0)
        text(d, (810, 900), "6 MESES", 76, CREAM, stroke=6)
        text(d, (810, 980), "DE NOCHE", 56, CREAM, stroke=6)
        if u > 0.3: timechip(img, "1 DÍA = 1 AÑO", t, st(5) + 0.3, y=330, col=AMBER)
        if u > 1.0: counter(d, lambda v: f"{int(v):,} HORAS DE SOL", 540, 1150, t, st(5) + 1.0, 1.6, 66, WHITE, 4380)
        if u > 3.0: stamp(img, "¡SIN PARAR!", 540, 1280, t, st(5) + 3.0, size=66, rot=4, face=BRAKE)
    elif i == 6:
        dusk_bg(img, 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿QUÉ SERÍA", 84, CREAM, stroke=9)
        text(d, (540, 425), "PEOR?", 96, AMBER, stroke=9)
        def ic_sun(lay, dd): sun_disc(dd, 290, 780, 95, t)
        def ic_night(lay, dd):
            rr = np.random.RandomState(3)
            for j in range(10):
                sx, sy = 640 + rr.rand() * 300, 620 + rr.rand() * 120
                dd.ellipse([P(sx - 4), P(sy - 4), P(sx + 4), P(sy + 4)], fill=(255, 255, 255, 220))
            crescent(dd, 790, 790, 95, (14, 20, 50))
        card(img, 290, 830, 420, 520, "SOL", AMBER, (60, 34, 14), t, st(6) + 0.2, ic_sun)
        card(img, 790, 830, 420, 520, "NOCHE", (180, 200, 255), (14, 20, 50), t, st(6) + 0.5, ic_night)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 830), "O", 70, TEAL, stroke=8)
        if t < en(6) - 1.5: pill(img, 540, 1230, "DIME CUÁL", 66, t, st(6) + 0.9, face=AMBER, fg=INK)
        else: pill(img, 540, 1230, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=TEAL, fg=INK)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.2, st(2) + 1.2, st(3) + 3.2, st(4) + 3.2, st(5) + 3.0]
