# AÑO NUEVO — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: medianoche de fiesta — vino/ciruela profundo a azul tinta, con oro, magenta y champán
# (muy distinta del azul hielo de solapagado y del verde-naranja de asteroide)
GOLD = (255, 204, 80); GOLD2 = (255, 236, 160); MAG = (255, 70, 170); CHAMP = (255, 246, 220)
TEAL = (60, 230, 210); WINE = (40, 6, 30); GRAPE = (120, 40, 140); GREENG = (150, 220, 90)

_NB = {}
def night_bg(img, t, warm=0.0, seed=1):
    """cielo de medianoche (vino -> tinta) con bokeh dorado que flota"""
    key = (round(warm, 2), seed)
    if key not in _NB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([8, 4, 22.0]); mid = np.array([46 + 40 * warm, 10, 50.0]); bot = np.array([90 + 80 * warm, 30 + 30 * warm, 70.0])
        f = np.clip(y / 0.6, 0, 1) ** 1.3
        arr = top * (1 - f)[..., None] + mid * f[..., None]
        hz = np.clip((y - 0.55) / 0.4, 0, 1) ** 1.6
        arr = arr * (1 - hz)[..., None] + bot * hz[..., None] + 0 * x[..., None]
        v = np.exp(-(x ** 2) * 0.8)[..., None] * 0.15 + 0.85
        arr = arr * v
        _NB[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_NB[key], (0, 0))
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); d._tmp = True
    r = np.random.RandomState(seed)
    for k in range(26):
        x0, y0, s = r.rand() * W, r.rand() * H, 0.4 + r.rand()
        y = (y0 - t * 30 * s) % (H + 200) - 100; x = x0 + 30 * math.sin(t * 0.6 + k)
        rr = 10 + 26 * s; col = (GOLD, MAG, CHAMP)[k % 3]
        a = int(40 + 30 * math.sin(t * 2 + k))
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=col + (a,))
    img.alpha_composite(lay)

def firework(img, x, y, t, period, ph, col, R=230, n=28, seed=0):
    """fuego artificial en bucle: subida + estallido con gravedad y destellos"""
    q = ((t + ph) % period) / period
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); d._tmp = True
    if q < 0.22:
        k = q / 0.22; yy = 1400 - (1400 - y) * eo(k)
        d.line([P(x), P(yy), P(x), P(yy + 70)], fill=CHAMP + (200,), width=I(5))
        glow(d, x, yy, 8, GOLD2, 200)
    else:
        k = (q - 0.22) / 0.78; fade = 1 - k ** 1.6
        rr = R * eo(min(1, k * 1.6))
        if k < 0.15: glow(d, x, y, 60 * (1 - k / 0.15) + 10, WHITE, 220)
        r = np.random.RandomState(seed)
        for j in range(n):
            a = j / n * 6.283 + r.rand() * 0.15
            px = x + math.cos(a) * rr * (0.85 + 0.15 * r.rand()); py = y + math.sin(a) * rr + 90 * k * k
            tx = x + math.cos(a) * rr * 0.7; ty = y + math.sin(a) * rr * 0.7 + 70 * k * k
            d.line([P(tx), P(ty), P(px), P(py)], fill=col + (int(170 * fade),), width=I(4))
            s = 6 * fade + 2
            d.ellipse([P(px - s), P(py - s), P(px + s), P(py + s)], fill=(255, 255, 255, int(255 * fade)))
        glow(d, x, y + 40 * k * k, rr * 0.55, col, int(70 * fade))
    img.alpha_composite(lay)

def confetti(img, t, n=60, seed=5, y0=240, y1=1360):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    cols = (GOLD, MAG, TEAL, CHAMP, (255, 120, 60))
    for k in range(n):
        x0, yb, s = r.rand() * W, r.rand() * (y1 - y0), 0.6 + r.rand()
        y = y0 + (yb + t * 180 * s) % (y1 - y0); x = x0 + 25 * math.sin(t * 2 * s + k)
        a = t * 4 * s + k; w = 14 * s * abs(math.cos(a)) + 3; h = 8 * s
        d.rectangle([P(x - w), P(y - h), P(x + w), P(y + h)], fill=cols[k % 5] + (255,))

def skyline_s(d, base=1360, col=(18, 6, 26), lit=(255, 214, 120), seed=3):
    r = np.random.RandomState(seed); x = -20
    while x < W + 20:
        w = 60 + r.rand() * 90; h = 120 + r.rand() * 280
        d.rectangle([P(x), P(base - h), P(x + w), P(base)], fill=col + (255,))
        for fy in range(int(h // 34)):
            for fx in range(int(w // 26)):
                if r.rand() < 0.35:
                    d.rectangle([P(x + 8 + fx * 26), P(base - h + 12 + fy * 34), P(x + 18 + fx * 26), P(base - h + 26 + fy * 34)], fill=lit + (230,))
        x += w + 6

def ziggurat(d, x, base, s=1.0, t=0):
    tiers = ((420, 110, (196, 140, 80)), (320, 100, (176, 120, 66)), (220, 90, (156, 104, 56)), (130, 80, (136, 88, 48)))
    y = base
    for w, h, c in tiers:
        d.rectangle([P(x - w * s / 2), P(y - h * s), P(x + w * s / 2), P(y)], fill=c + (255,))
        d.rectangle([P(x - w * s / 2), P(y - h * s), P(x + w * s / 2), P(y - h * s + 10 * s)], fill=tuple(min(255, int(v * 1.25)) for v in c) + (255,))
        y -= h * s
    d.polygon([(P(x - 40 * s), P(base)), (P(x + 40 * s), P(base)), (P(x + 20 * s), P(base - 300 * s)), (P(x - 20 * s), P(base - 300 * s))], fill=(120, 76, 40, 255))
    for k in range(2):
        fx = x + (-1 if k else 1) * 60 * s
        fl = 14 * s + 4 * math.sin(t * 9 + k)
        glow(d, fx, y - 14 * s, 24 * s, (255, 150, 40), 160)
        d.ellipse([P(fx - fl / 2), P(y - 14 * s - fl), P(fx + fl / 2), P(y - 14 * s)], fill=(255, 210, 90, 255))

def laurel(d, x, y, r, k=1.0):
    n = int(11 * k)
    for side in (-1, 1):
        for j in range(n):
            a = math.radians(200 - j * 13) if side < 0 else math.radians(-20 + j * 13)
            px = x + math.cos(a) * r; py = y - math.sin(a) * r * 1.05 + 40
            rot = a + side * 0.6
            lx, ly = math.cos(rot) * 34, -math.sin(rot) * 34
            d.polygon([(P(px), P(py)), (P(px + lx * 0.5 - ly * 0.35), P(py + ly * 0.5 + lx * 0.35)), (P(px + lx), P(py + ly)), (P(px + lx * 0.5 + ly * 0.35), P(py + ly * 0.5 - lx * 0.35))], fill=(GOLD if j % 2 else (230, 170, 50)) + (255,))

def cal_page(img, x, y, s, month, day, t, t0, flip=0.0, head=(220, 40, 70)):
    a = back((t - t0) / 0.4)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle([P(x - 190 * s), P(y - 220 * s + 16), P(x + 190 * s), P(y + 220 * s + 16)], P(30 * s), fill=(0, 0, 0, 120))
    d.rounded_rectangle([P(x - 190 * s), P(y - 220 * s), P(x + 190 * s), P(y + 220 * s)], P(30 * s), fill=CHAMP + (255,))
    d.rounded_rectangle([P(x - 190 * s), P(y - 220 * s), P(x + 190 * s), P(y - 100 * s)], P(30 * s), fill=head + (255,))
    d.rectangle([P(x - 190 * s), P(y - 140 * s), P(x + 190 * s), P(y - 100 * s)], fill=head + (255,))
    for rx in (-100, 100): d.rounded_rectangle([P(x + rx * s - 12 * s), P(y - 250 * s), P(x + rx * s + 12 * s), P(y - 190 * s)], P(10 * s), fill=(80, 80, 96, 255))
    d.text((P(x), P(y - 160 * s)), month, font=F(BLACK, int(64 * s)), fill=WHITE + (255,), anchor="mm")
    d.text((P(x), P(y + 60 * s)), day, font=F(BLACK, int(230 * s)), fill=INK + (255,), anchor="mm")
    place(img, lay, x, y, a, -4 * (1 - a))

def grape(d, x, y, r, lit=True):
    c = GRAPE if lit else (70, 40, 80)
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=c + (255,), outline=(60, 10, 70, 255), width=I(3))
    d.ellipse([P(x - r * 0.55), P(y - r * 0.6), P(x - r * 0.15), P(y - r * 0.2)], fill=(220, 170, 240, 230))

def disco_ball(img, x, y, R, t, sparkle=1.0):
    """bola de cristal facetada (Times Square)"""
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); d._tmp = True
    glow(d, x, y, R * 1.05, (120, 200, 255), int(90 * sparkle))
    d.ellipse([P(x - R), P(y - R), P(x + R), P(y + R)], fill=(70, 110, 190, 255))
    rows = 12
    for i_ in range(rows):
        la0 = -math.pi / 2 + i_ * math.pi / rows; la1 = la0 + math.pi / rows
        ncol = max(4, int(18 * math.cos((la0 + la1) / 2)))
        for j in range(ncol):
            lo0 = -math.pi / 2 + ((j / ncol + t * 0.05) % 1) * math.pi; lo1 = lo0 + math.pi / ncol
            if lo1 > math.pi / 2: continue
            pts = []
            for la, lo in ((la0, lo0), (la0, lo1), (la1, lo1), (la1, lo0)):
                pts.append((P(x + R * math.cos(la) * math.sin(lo)), P(y + R * math.sin(la))))
            sh = 0.45 + 0.55 * max(0, math.cos(lo0 + 0.6) * math.cos(la0 + 0.5))
            tw = 0.5 + 0.5 * math.sin(t * 5 + i_ * 3.1 + j * 1.7)
            hue = ((255, 90, 200), (90, 200, 255), (255, 220, 120), (140, 255, 220))[(i_ + j) % 4]
            c = tuple(int(min(255, v * sh * (0.75 + 0.35 * tw))) for v in hue)
            d.polygon(pts, fill=c + (255,), outline=(255, 255, 255, 140))
    for k in range(5):
        a = k * 1.3 + t
        sx = x + R * 0.7 * math.cos(a); sy = y + R * 0.6 * math.sin(a * 1.3)
        if math.sin(t * 7 + k * 2) > 0.3:
            glow(d, sx, sy, 14, WHITE, 220)
            d.line([P(sx - 30), P(sy), P(sx + 30), P(sy)], fill=(255, 255, 255, 230), width=I(3))
            d.line([P(sx), P(sy - 30), P(sx), P(sy + 30)], fill=(255, 255, 255, 230), width=I(3))
    img.alpha_composite(lay)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        night_bg(img, t, 0.4)
        firework(img, 250, 640, t, 1.9, 0.9, GOLD, 220, seed=1)
        firework(img, 820, 560, t, 2.3, 1.6, MAG, 250, seed=2)
        firework(img, 560, 760, t, 1.7, 0.3, TEAL, 190, seed=3)
        d = ImageDraw.Draw(img, "RGBA")
        skyline_s(d, 1370)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 980, 220, GOLD, 90)
        text(d, (540, 980), "2027", 230, GOLD2, stroke=12)
        text(d, (540, 300), "5 DATOS DEL AÑO NUEVO", 70, CHAMP, stroke=8)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.15, face=MAG, fg=WHITE)
        confetti(img, t, 40, y0=240, y1=1360)
        if t > en(0) - 0.8: stamp(img, "¡Y SON REALES!", 540, 1180, t, en(0) - 0.8, size=78, rot=-5, face=(220, 40, 90))
    elif i == 1:
        night_bg(img, t, 0.9, seed=2)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 900, 720, 60, (255, 240, 200), 120)
        d.ellipse([P(855), P(675), P(945), P(765)], fill=(255, 244, 210, 255))
        d.ellipse([P(882), P(662), P(972), P(752)], fill=(70, 18, 50, 255))
        sl = layer(); ds = ImageDraw.Draw(sl, "RGBA")
        pts = [(P(x), P(1160 - 30 * math.sin(x / 160))) for x in range(0, W + 20, 20)]
        ds.polygon([(0, P(1380))] + pts + [(P(W), P(1380))], fill=(150, 90, 60, 255))
        img.alpha_composite(sl)
        d = ImageDraw.Draw(img, "RGBA")
        ziggurat(d, 330, 1170, 0.95, t)
        counter(d, lambda v: f"{int(v):,} AÑOS", 540, 560, t, st(1) + 0.2, 1.6, 96, GOLD2, 4000)
        # 11 días de fiesta: fichas que se encienden
        for k in range(11):
            row, col = divmod(k, 6)
            x = 640 + col * 70 - (0 if row == 0 else -35); y = 1010 + row * 80
            if col > 5: continue
            on = u > 1.4 + k * 0.18
            d.rounded_rectangle([P(x - 28), P(y - 28), P(x + 28), P(y + 28)], P(10), fill=((GOLD if on else (60, 30, 60)) + (255,)), outline=WHITE + (200,), width=I(3))
            if on: text(d, (x, y + 2), str(k + 1), 30, INK, stroke=0)
        if u > 1.5: text(d, (800, 930), "DÍAS DE FIESTA", 40, CHAMP, stroke=5)
        num_badge(img, 1, t, st(1) - 0.1)
        if u > en(1) - st(1) - 1.0: stamp(img, "¡EN BABILONIA!", 540, 1260, t, en(1) - 1.0, size=64, rot=-4, face=(220, 40, 90))
    elif i == 2:
        night_bg(img, t, 0.2, seed=3)
        d = ImageDraw.Draw(img, "RGBA")
        # columnas romanas
        for cx in (110, 970):
            d.rectangle([P(cx - 50), P(560), P(cx + 50), P(1350)], fill=(230, 220, 200, 255))
            for f in range(4): d.line([P(cx - 30 + f * 20), P(580), P(cx - 30 + f * 20), P(1330)], fill=(190, 178, 160, 255), width=I(5))
            d.rectangle([P(cx - 70), P(540), P(cx + 70), P(580)], fill=(245, 236, 216, 255))
            d.rectangle([P(cx - 70), P(1330), P(cx + 70), P(1360)], fill=(245, 236, 216, 255))
        g = eo(clamp(u / 1.2))
        laurel(d, 540, 820, 270, g)
        cal_page(img, 540, 840, 1.0, "ENERO", "1", t, st(2) + 0.2)
        if u > 1.6: pill(img, 540, 1180, "JULIO CÉSAR · 46 a. C.", 52, t, st(2) + 1.6, face=GOLD, fg=INK)
        if u > 2.8: pill(img, 540, 1300, "ENERO = JANO, DIOS DEL INICIO", 38, t, st(2) + 2.8, face=(120, 30, 90), fg=WHITE)
        num_badge(img, 2, t, st(2) - 0.1)
    elif i == 3:
        night_bg(img, t, 0.6, seed=4)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 860, 300, GRAPE, 60)
        ang = 6.283 * (11 + clamp(u / 3.4)) / 12
        clockf(d, 540, 860, 150, ang * 12, col=GOLD2)
        n = int(clamp((u - 0.3) / 3.0) * 12 + 0.999)
        for k in range(12):
            a = k / 12 * 6.283
            gx = 540 + math.sin(a) * 300; gy = 860 - math.cos(a) * 300
            if k < n:
                lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
                grape(dl, gx, gy, 42, True)
                place(img, lay, gx, gy, back((u - 0.3 - k * 0.25) / 0.3))
        d = ImageDraw.Draw(img, "RGBA")
        if u > 1.4: pill(img, 540, 1270, "PUERTA DEL SOL · MADRID", 48, t, st(3) + 1.4, face=GREENG, fg=INK)
        text(d, (540, 540), f"{min(12, n)} UVAS", 70, CHAMP, stroke=8) if n > 0 else None
        num_badge(img, 3, t, st(3) - 0.1)
        if u > en(3) - st(3) - 0.9: stamp(img, "¡+100 AÑOS!", 540, 860, t, en(3) - 0.9, size=70, rot=6, face=(220, 40, 90))
    elif i == 4:
        night_bg(img, t, 0.3, seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        skyline_s(d, 1370, col=(14, 10, 30), lit=(120, 220, 255), seed=8)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([P(530), P(560), P(550), P(1370)], fill=(150, 150, 170, 255))
        k = eo(clamp(u / 4.6))
        by = 700 + 330 * k
        disco_ball(img, 540, by, 190, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,}", 250, 1210, t, st(4) + 2.6, 1.6, 84, GOLD2, 5280)
        if u > 2.6: text(d, (250, 1290), "CRISTALES", 40, CHAMP, stroke=5)
        if u > 0.8: pill(img, 840, 1230, "+5,000 KG", 60, t, st(4) + 0.8, face=MAG, fg=WHITE)
        num_badge(img, 4, t, st(4) - 0.1)
        text(d, (540, 540), "TIMES SQUARE", 56, CHAMP, stroke=7) if u > 0.3 else None
    elif i == 5:
        night_bg(img, t, 0.0, seed=6)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(60):
            r = np.random.RandomState(k)
            x, y = r.rand() * W, 240 + r.rand() * 1100
            glow(d, x, y, 2 + 2 * r.rand(), WHITE, int(120 + 100 * math.sin(t * 3 + k)))
        put_sphere(img, 540, 860, 270, 2.6 - t * 0.35, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        # fuegos que recorren el globo de este a oeste
        for j in range(6):
            ph = (u * 0.5 + j / 6) % 1
            if 0.15 < ph < 0.85:
                fx = 540 + 230 * math.cos(ph * math.pi); fy = 760 + 160 * math.sin(j * 1.7)
                glow(d, fx, fy, 16, (GOLD, MAG, TEAL)[j % 3], 220)
        if u > 0.5: pill(img, 270, 560, "KIRIBATI · 1.º", 42, t, st(5) + 0.5, face=GOLD, fg=INK)
        if u > 1.3: pill(img, 790, 1170, "ISLA BAKER · ÚLTIMA", 40, t, st(5) + 1.3, face=TEAL, fg=INK)
        counter(d, lambda v: f"{int(v)} HORAS", 540, 1290, t, st(5) + 1.6, 1.8, 92, GOLD2, 26)
        num_badge(img, 5, t, st(5) - 0.1)
        if u > en(5) - st(5) - 1.0: stamp(img, "¡MÁS DE UN DÍA!", 540, 860, t, en(5) - 1.0, size=64, rot=-5, face=(220, 40, 90))
    elif i == 6:
        night_bg(img, t, 0.5, seed=7)
        firework(img, 200, 700, t, 2.0, 0.4, GOLD, 170, seed=4)
        firework(img, 880, 680, t, 2.2, 1.2, MAG, 180, seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "¿CUÁL DE LOS 5", 86, CHAMP, stroke=9)
        text(d, (540, 435), "NO SABÍAS?", 100, GOLD, stroke=9)
        for k in range(5):
            x = 180 + k * 180; y = 900 + 18 * math.sin(t * 5 + k)
            a = back((u - 0.2 - k * 0.12) / 0.35)
            if a <= 0.01: continue
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
            col = (GOLD, MAG, TEAL, GREENG, (255, 140, 70))[k]
            glow(dl, x, y, 70, col, 90)
            dl.ellipse([P(x - 70), P(y - 70), P(x + 70), P(y + 70)], fill=col + (255,), outline=WHITE + (255,), width=I(6))
            dl.text((P(x), P(y + 4)), str(k + 1), font=F(BLACK, 96), fill=INK + (255,), anchor="mm")
            place(img, lay, x, y, a)
        confetti(img, t, 30, seed=9, y0=1000, y1=1360)
        if t < en(6) - 1.5: pill(img, 540, 1220, "DIME EL NÚMERO", 60, t, st(6) + 0.8, face=GOLD, fg=INK)
        else: pill(img, 540, 1220, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, en(1) - 1.0, st(2) + 1.6, en(3) - 0.9, st(4) + 2.6, en(5) - 1.0]
