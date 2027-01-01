# SINABEJAS — "¿Qué pasaría si…?" desaparecen todas las abejas (se ejecuta dentro de engine/viral.py)
# Paleta: panal — miel dorada a crema cálida con hexágonos, pradera verde hoja, acentos cacao, rosa y violeta
# (distinta del cielo celeste/lima de saltotodos y de la nebulosa vino de agujeronegro)
HONEY = (255, 176, 20); AMBER = (225, 118, 10); CREAMY = (255, 244, 214); COCOA = (58, 30, 12)
LEAF = (86, 170, 70); LEAFD = (34, 104, 52); PINK = (255, 110, 160); VIOLET = (150, 90, 220); OKG = (40, 170, 90)

_BG = {}
def comb_bg(img, meadow=True, gy=1180, grey=0.0):
    key = (meadow, gy, round(grey, 2))
    if key not in _BG:
        w, h = 540, 960
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([255, 196, 60.0]); bot = np.array([255, 238, 196.0])
        f = np.clip(y / 0.8, 0, 1)[..., None]
        arr = top * (1 - f) + bot * f + 0 * x[..., None]
        glowc = np.exp(-((x * 1.2) ** 2 + ((y - 0.42) * 2.4) ** 2))[..., None]
        arr = arr + glowc * np.array([0, 20, 40.0])
        base = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        dd = ImageDraw.Draw(base, "RGBA")
        r = 34
        for row in range(-1, 32):
            for col in range(-1, 12):
                cx = col * r * 1.732 + (r * 0.866 if row % 2 else 0); cy = row * r * 1.5
                pts = [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(7)]
                dd.line(pts, fill=(225, 140, 20, 70), width=3)
        if meadow:
            g0 = gy / 2
            dd.rectangle([0, g0, w, h], fill=LEAF + (255,))
            dd.rectangle([0, g0 + 90, w, h], fill=LEAFD + (255,))
            RM = np.random.RandomState(5)
            for _ in range(70):
                fx, fy = RM.rand() * w, g0 + 8 + RM.rand() * (h - g0 - 8)
                c = [PINK, VIOLET, CREAMY, HONEY][RM.randint(4)]
                dd.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=c + (255,))
        if grey > 0:
            g = base.convert("L").convert("RGBA")
            base = Image.blend(base, g, grey)
        _BG[key] = base.resize((W * K, H * K), Image.BICUBIC)
    img.paste(_BG[key], (0, 0))

def bee(d, x, y, s, t, rot=0.0, ph=0.0):
    """abeja: centro en (x, y)"""
    flap = math.sin(t * 40 + ph)
    wy = 28 * s * (0.6 + 0.4 * flap)
    for sx in (-1, 1):
        d.ellipse([P(x - 6 * s + sx * 4 * s - 26 * s), P(y - 40 * s - wy), P(x - 6 * s + sx * 4 * s + 26 * s), P(y - 6 * s)], fill=(235, 246, 255, 255), outline=COCOA + (255,), width=max(1, I(3 * s)))
    d.ellipse([P(x - 52 * s), P(y - 30 * s), P(x + 44 * s), P(y + 30 * s)], fill=(255, 200, 30, 255), outline=COCOA + (255,), width=max(1, I(4 * s)))
    for k in (-18, 4, 24):
        d.chord([P(x + k * s - 8 * s), P(y - 30 * s), P(x + k * s + 8 * s), P(y + 30 * s)], 0, 360, fill=COCOA + (255,))
    d.polygon([(P(x - 52 * s), P(y - 6 * s)), (P(x - 70 * s), P(y)), (P(x - 52 * s), P(y + 6 * s))], fill=COCOA + (255,))
    d.ellipse([P(x + 30 * s), P(y - 22 * s), P(x + 70 * s), P(y + 22 * s)], fill=COCOA + (255,))
    d.ellipse([P(x + 50 * s), P(y - 12 * s), P(x + 62 * s), P(y)], fill=WHITE + (255,))
    d.line([P(x + 58 * s), P(y - 20 * s), P(x + 72 * s), P(y - 44 * s)], fill=COCOA + (255,), width=max(1, I(4 * s)))
    d.line([P(x + 48 * s), P(y - 20 * s), P(x + 52 * s), P(y - 46 * s)], fill=COCOA + (255,), width=max(1, I(4 * s)))

def flower(d, x, y, s, col, droop=0.0):
    d.line([P(x), P(y), P(x + 20 * droop * s), P(y + 120 * s)], fill=LEAFD + (255,), width=I(8 * s))
    cy = y + 30 * droop * s; cx = x + 20 * droop * s
    for k in range(6):
        a = k * 1.047
        px, py = cx + math.cos(a) * 26 * s, cy + math.sin(a) * 26 * s
        d.ellipse([P(px - 20 * s), P(py - 20 * s), P(px + 20 * s), P(py + 20 * s)], fill=col + (255,))
    d.ellipse([P(cx - 15 * s), P(cy - 15 * s), P(cx + 15 * s), P(cy + 15 * s)], fill=HONEY + (255,), outline=COCOA + (255,), width=I(3 * s))

def apple(d, x, y, s, g=0.0):
    c = tuple(int(a * (1 - g) + b * g) for a, b in zip((230, 40, 50), (150, 140, 130)))
    d.ellipse([P(x - 90 * s), P(y - 80 * s), P(x + 10 * s), P(y + 90 * s)], fill=c + (255,))
    d.ellipse([P(x - 10 * s), P(y - 80 * s), P(x + 90 * s), P(y + 90 * s)], fill=c + (255,))
    d.ellipse([P(x - 60 * s), P(y - 50 * s), P(x - 30 * s), P(y - 10 * s)], fill=(255, 255, 255, 110))
    d.line([P(x), P(y - 70 * s), P(x + 10 * s), P(y - 120 * s)], fill=COCOA + (255,), width=I(10 * s))
    d.ellipse([P(x + 10 * s), P(y - 120 * s), P(x + 70 * s), P(y - 90 * s)], fill=LEAF + (255,))

def avocado(d, x, y, s, g=0.0):
    out = tuple(int(a * (1 - g) + b * g) for a, b in zip((40, 90, 30), (110, 110, 100)))
    inn = tuple(int(a * (1 - g) + b * g) for a, b in zip((200, 230, 110), (190, 190, 180)))
    d.ellipse([P(x - 55 * s), P(y - 120 * s), P(x + 55 * s), P(y + 10 * s)], fill=out + (255,))
    d.ellipse([P(x - 85 * s), P(y - 40 * s), P(x + 85 * s), P(y + 120 * s)], fill=out + (255,))
    d.ellipse([P(x - 42 * s), P(y - 100 * s), P(x + 42 * s), P(y + 10 * s)], fill=inn + (255,))
    d.ellipse([P(x - 68 * s), P(y - 24 * s), P(x + 68 * s), P(y + 102 * s)], fill=inn + (255,))
    d.ellipse([P(x - 38 * s), P(y + 0 * s), P(x + 38 * s), P(y + 76 * s)], fill=(140, 80, 30, 255))

def onion(d, x, y, s, g=0.0):
    c = tuple(int(a * (1 - g) + b * g) for a, b in zip((170, 70, 150), (140, 130, 140)))
    d.ellipse([P(x - 85 * s), P(y - 60 * s), P(x + 85 * s), P(y + 100 * s)], fill=c + (255,))
    d.polygon([(P(x - 50 * s), P(y - 40 * s)), (P(x), P(y - 130 * s)), (P(x + 50 * s), P(y - 40 * s))], fill=c + (255,))
    for k in (-40, 0, 40):
        d.arc([P(x - 60 * s + k * s * 0.3), P(y - 50 * s), P(x + 60 * s + k * s * 0.3), P(y + 95 * s)], 250 if k < 0 else 280, 110 if k > 0 else 80, fill=(255, 255, 255, 120), width=I(4 * s))
    d.line([P(x), P(y - 130 * s), P(x + 8 * s), P(y - 170 * s)], fill=LEAF + (255,), width=I(10 * s))

def almond(d, x, y, s, rot=0):
    lay_pts = []
    for k in range(40):
        a = k / 40 * 6.283
        px = math.cos(a) * 60; py = math.sin(a) * 38 * (1 - 0.35 * math.cos(a))
        r = math.radians(rot)
        lay_pts.append((P(x + (px * math.cos(r) - py * math.sin(r)) * s), P(y + (px * math.sin(r) + py * math.cos(r)) * s)))
    d.polygon(lay_pts, fill=(190, 120, 60, 255), outline=COCOA + (255,))
    d.line([P(x - 30 * s), P(y - 6 * s), P(x + 20 * s), P(y - 10 * s)], fill=(140, 80, 40, 255), width=I(4 * s))

def wheat(d, x, y, s, sway):
    tx = x + sway * 40 * s
    d.line([P(x), P(y), P(tx), P(y - 300 * s)], fill=(200, 150, 50, 255), width=I(8 * s))
    for k in range(7):
        f = k / 7
        cx = x + (tx - x) * (0.55 + f * 0.45); cy = y - 300 * s * (0.55 + f * 0.45)
        for sd in (-1, 1):
            d.ellipse([P(cx + sd * 18 * s - 12 * s), P(cy - 18 * s), P(cx + sd * 18 * s + 12 * s), P(cy + 18 * s)], fill=(240, 196, 80, 255), outline=(170, 110, 30, 255))

def corn(d, x, y, s):
    d.ellipse([P(x - 55 * s), P(y - 150 * s), P(x + 55 * s), P(y + 130 * s)], fill=(255, 214, 50, 255), outline=AMBER + (255,), width=I(4 * s))
    for k in range(-5, 6):
        d.line([P(x - 50 * s), P(y + k * 24 * s), P(x + 50 * s), P(y + k * 24 * s)], fill=(230, 160, 20, 255), width=I(3 * s))
    for k in (-24, 0, 24):
        d.line([P(x + k * s), P(y - 140 * s), P(x + k * s), P(y + 120 * s)], fill=(230, 160, 20, 255), width=I(3 * s))
    d.polygon([(P(x - 60 * s), P(y + 140 * s)), (P(x - 95 * s), P(y - 60 * s)), (P(x - 20 * s), P(y + 60 * s))], fill=LEAF + (255,))
    d.polygon([(P(x + 60 * s), P(y + 140 * s)), (P(x + 95 * s), P(y - 60 * s)), (P(x + 20 * s), P(y + 60 * s))], fill=LEAF + (255,))

def rice(d, x, y, s):
    R2 = np.random.RandomState(2)
    for _ in range(60):
        rx, ry = x + (R2.rand() - 0.5) * 200 * s, y - 20 * s - R2.rand() * 60 * s * (1 - abs(R2.rand() - 0.5))
        d.ellipse([P(rx - 10 * s), P(ry - 5 * s), P(rx + 10 * s), P(ry + 5 * s)], fill=(255, 255, 250, 255), outline=(200, 200, 190, 255))
    d.chord([P(x - 130 * s), P(y - 80 * s), P(x + 130 * s), P(y + 120 * s)], 0, 180, fill=(70, 120, 200, 255))
    d.rectangle([P(x - 130 * s), P(y + 16 * s), P(x + 130 * s), P(y + 26 * s)], fill=CREAMY + (255,))

def hive(d, x, y, s, col=CREAMY):
    d.rounded_rectangle([P(x - 50 * s), P(y - 60 * s), P(x + 50 * s), P(y)], P(6 * s), fill=col + (255,), outline=COCOA + (255,), width=max(1, I(3 * s)))
    d.rectangle([P(x - 56 * s), P(y - 70 * s), P(x + 56 * s), P(y - 58 * s)], fill=AMBER + (255,))
    d.rectangle([P(x - 14 * s), P(y - 12 * s), P(x + 14 * s), P(y - 4 * s)], fill=COCOA + (255,))

def swarm(d, t, n, cx, cy, rx, ry, s, seed=7, fade=1.0):
    R = np.random.RandomState(seed)
    for k in range(n):
        if R.rand() > fade: continue
        a = t * (0.6 + R.rand()) + R.rand() * 6.28
        x = cx + math.cos(a) * rx * (0.4 + 0.6 * R.rand()); y = cy + math.sin(a * 1.3) * ry * (0.4 + 0.6 * R.rand())
        bee(d, x, y, s * (0.7 + 0.5 * R.rand()), t, ph=k)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        comb_bg(img, gy=1160)
        d = ImageDraw.Draw(img, "RGBA")
        for k, (fx, c) in enumerate(((120, PINK), (300, VIOLET), (800, PINK), (960, CREAMY))):
            flower(d, fx, 1120 + 10 * math.sin(t * 2 + k), 1.2, c)
        fade = 1 - clamp((u - 2.2) / 1.2)
        swarm(d, t, 14, 540, 900, 460, 220, 0.55, fade=fade)
        glow(d, 540, 760, 240, HONEY, 90, 6)
        by = 760 + 18 * math.sin(t * 3)
        bee(d, 540, by, 3.0 * (0.6 + 0.4 * fade), t)
        if u > 2.2:
            k = eo(clamp((u - 2.2) / 0.4))
            d.ellipse([P(540 - 250), P(by - 250), P(540 + 250), P(by + 250)], outline=RED + (int(255 * k),), width=I(26))
            d.line([P(540 - 177), P(by + 177), P(540 + 177), P(by - 177)], fill=RED + (int(255 * k),), width=I(26))
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 82, CREAMY, stroke=9)
        pill(img, 540, 415, "DESAPARECEN LAS ABEJAS", 56, t, 0.0, face=COCOA, fg=HONEY)
        if t > en(0) - 0.8: stamp(img, "¡TODAS, DE GOLPE!", 540, 1090, t, en(0) - 0.8, size=80, rot=-5, face=RED)
    elif i == 1:
        comb_bg(img, meadow=False)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "UN MITO FAMOSO", 80, CREAMY, stroke=9)
        # tarjeta con la "cita"
        k = back(u / 0.4)
        if k > 0.01:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.rounded_rectangle([P(150), P(520), P(930), P(1080)], P(36), fill=(0, 0, 0, 90))
            dl.rounded_rectangle([P(140), P(500), P(920), P(1060)], P(36), fill=CREAMY + (255,), outline=COCOA + (255,), width=I(8))
            text(dl, (230, 600), "“", 200, AMBER, stroke=0)
            text(dl, (540, 650), "SIN ABEJAS,", 64, COCOA, stroke=0)
            text(dl, (540, 740), "AL HUMANO LE", 64, COCOA, stroke=0)
            text(dl, (540, 830), "QUEDAN 4 AÑOS", 72, RED, stroke=0)
            text(dl, (540, 960), "— ¿EINSTEIN?", 56, AMBER, stroke=0)
            place(img, lay, 540, 780, k, -3)
        d = ImageDraw.Draw(img, "RGBA")
        bee(d, 880, 470 + 14 * math.sin(t * 4), 1.0, t)
        if u > 1.5: timechip(img, "APARECIÓ EN 1965", t, st(1) + 1.5, y=1200, col=AMBER)
        if u > 2.3: stamp(img, "¡FALSO!", 540, 780, t, st(1) + 2.3, size=130, rot=-10, face=RED)
    elif i == 2:
        comb_bg(img, gy=1180)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, n=14, col=WHITE, dirx=1, a=150)
        for k in range(9):
            wheat(d, 80 + k * 115, 1240, 1.05, math.sin(t * 2.5 + k * 0.5))
        rice(d, 300, 760, 1.2)
        corn(d, 780, 740, 1.05)
        text(d, (540, 300), "LOS POLINIZA", 76, CREAMY, stroke=9)
        pill(img, 540, 410, "EL VIENTO", 66, t, st(2) + 0.2, face=CREAMY, fg=COCOA)
        if u > 2.6: stamp(img, "¡SE SALVAN!", 540, 1010, t, st(2) + 2.6, size=84, rot=4, face=OKG)
    elif i == 3:
        g = eo(clamp((u - 1.4) / 1.6))
        comb_bg(img, gy=1200, grey=0.55 * g)
        d = ImageDraw.Draw(img, "RGBA")
        sh = 1 - 0.18 * g
        apple(d, 210, 820 + 40 * g, 1.2 * sh, g)
        avocado(d, 540, 800 + 40 * g, 1.25 * sh, g)
        onion(d, 870, 820 + 40 * g, 1.15 * sh, g)
        text(d, (210, 1040), "MANZANA", 44, CREAMY, stroke=6)
        text(d, (540, 1040), "AGUACATE", 44, CREAMY, stroke=6)
        text(d, (870, 1040), "CEBOLLA", 44, CREAMY, stroke=6)
        if u < 1.4:
            for k, fx in enumerate((210, 540, 870)):
                bee(d, fx + 60 * math.sin(t * 3 + k), 590 + 20 * math.cos(t * 4 + k), 0.8, t, ph=k)
        text(d, (540, 300), "DEPENDEN DE ELLAS", 72, CREAMY, stroke=9)
        if u > 2.9: stamp(img, "¡CASI DESAPARECEN!", 540, 1200, t, st(3) + 2.9, size=72, rot=-4, face=RED)
    elif i == 4:
        comb_bg(img, gy=1220)
        d = ImageDraw.Draw(img, "RGBA")
        # filas de colmenas que se llenan
        fill = eo(clamp((u - 0.2) / 2.6))
        n = int(48 * fill)
        for k in range(n):
            r, c = divmod(k, 8)
            hive(d, 135 + c * 116, 760 + r * 90, 0.95, [CREAMY, (255, 220, 150), (200, 230, 255)][(r + c) % 3])
        for k in range(3):
            bee(d, 200 + k * 330 + 40 * math.sin(t * 3 + k), 640 + 18 * math.cos(t * 5 + k), 0.7, t, ph=k)
        counter(d, lambda v: f"{int(v):,}", 540, 310, t, st(4) + 0.1, 2.4, 110, COCOA, 2000000)
        text(d, (540, 425), "COLMENAS AL AÑO", 56, CREAMY, stroke=7)
        for k, ax in enumerate((180, 540, 900)):
            almond(d, ax, 1290 + 6 * math.sin(t * 3 + k), 1.0, -20 + 20 * k)
        if u > 3.5: stamp(img, "¡SOLO PARA ALMENDRAS!", 540, 1150, t, st(4) + 3.5, size=64, rot=4, face=AMBER)
    elif i == 5:
        comb_bg(img, meadow=False)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 540, 840
        put_sphere(img, cx, cy, 210, t * 0.35, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        # rastro de la abeja dando 2 vueltas
        k = eo(clamp((u - 0.3) / 3.6))
        ang = k * 2 * 6.283
        pts = []
        for j in range(int(120 * k) + 1):
            a = j / 120 * 2 * 6.283 - 1.57
            rr = 290 + 30 * (a + 1.57) / 6.283
            pts.append((P(cx + math.cos(a) * rr), P(cy + math.sin(a) * rr * 0.55)))
        if len(pts) > 1: d.line(pts, fill=AMBER + (255,), width=I(8))
        a = ang - 1.57; rr = 290 + 30 * (a + 1.57) / 6.283
        bee(d, cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.55, 0.9, t)
        text(d, (540, 470), f"VUELTA {min(2, 1 + int(k * 2))}", 56, COCOA, stroke=0)
        jar(d, 860, 1180, 0.75, t)
        counter(d, lambda v: f"{v:.1f} MILLONES", 540, 300, t, st(5) + 0.1, 2.0, 88, COCOA, 2.0)
        text(d, (540, 395), "DE FLORES · ½ KILO DE MIEL", 44, CREAMY, stroke=6)
        if u > 3.9: stamp(img, "¡2 VUELTAS AL PLANETA!", 480, 1240, t, st(5) + 3.9, size=62, rot=-4, face=RED)
    elif i == 6:
        comb_bg(img, gy=1200)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 310), "¿QUÉ EXTRAÑARÍAS", 80, CREAMY, stroke=9)
        text(d, (540, 410), "MÁS?", 100, COCOA, stroke=0)
        for k, (fx, nm) in enumerate(((200, "AGUACATE"), (540, "MANZANA"), (880, "MIEL"))):
            pop = back((u - 0.3 - k * 0.25) / 0.4)
            if pop <= 0.01: continue
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.ellipse([P(fx - 150), P(780 - 150), P(fx + 150), P(780 + 150)], fill=CREAMY + (255,), outline=COCOA + (255,), width=I(8))
            if k == 0: avocado(dl, fx, 780, 0.95)
            elif k == 1: apple(dl, fx, 800, 0.95)
            else: jar(dl, fx, 800, 0.62, t)
            text(dl, (fx, 990), nm, 50, CREAMY, stroke=7)
            place(img, lay, fx, 780, pop, 4 * math.sin(t * 2 + k))
        d = ImageDraw.Draw(img, "RGBA")
        bee(d, 540 + 300 * math.sin(t * 1.4), 1100 + 20 * math.sin(t * 5), 0.9, t)
        if t < en(6) - 1.5: pill(img, 540, 1270, "DÍMELO EN 1 PALABRA", 62, t, st(6) + 0.6, face=COCOA, fg=HONEY)
        else: pill(img, 540, 1270, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.3, st(2) + 2.6, st(3) + 2.9, st(4) + 3.5, st(5) + 3.9]
