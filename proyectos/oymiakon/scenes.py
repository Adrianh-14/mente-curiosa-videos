# OYMIAKÓN — "Supongamos que…" Parte 1 (se ejecuta dentro de engine/viral.py)
# Paleta: noche polar — azul petróleo profundo, aurora verde esmeralda, nieve blanca azulada,
# ventanas ámbar y fuego naranja. Distinta del crepúsculo malva/durazno de pluton.
AUR = (70, 255, 170); TEAL = (40, 200, 200); AMBER = (255, 176, 60); FROST = (190, 235, 255)
SNOWC = (232, 242, 255); WOOD = (110, 68, 42); FIRE = (255, 120, 30); MAG = (200, 90, 255)

_STARL = {}
def _stars(seed):
    if seed not in _STARL:
        lay = layer(); dd = ImageDraw.Draw(lay); r = np.random.RandomState(80 + seed)
        for k in range(300):
            sx, sy = r.rand() * W * K, r.rand() * H * K * 0.6; m = r.rand() ** 4; rad = 1.2 + 4 * m
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=(220, 240, 255, int(80 + 160 * r.rand())))
        g = lay.filter(ImageFilter.GaussianBlur(5)); g.alpha_composite(lay); _STARL[seed] = g
    return _STARL[seed]

def polar(img, t, seed=1, aur=1.0, day=0.0, yb=0.3):
    w, h = 135, 240
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    top = np.array([3, 8, 24.0]) * (1 - day) + np.array([40, 70, 120.0]) * day
    low = np.array([10, 50, 72.0]) * (1 - day) + np.array([250, 150, 110.0]) * day
    f = np.clip(y / 0.75, 0, 1)[..., None]
    arr = top * (1 - f) + low * f + 0 * x[..., None]
    if aur > 0:
        c = yb + 0.05 * np.sin(x * 6 + t * 0.7 + seed) + 0.03 * np.sin(x * 13 - t * 1.1)
        band = np.exp(-(((y - c) / 0.035) ** 2))
        cur = np.clip((c + 0.02 - y) / 0.16, 0, 1) * (y < c + 0.02)  # cortinas hacia arriba
        rays = 0.55 + 0.45 * np.sin(x * 55 + 3 * np.sin(x * 5 + t * 0.5) - t * 0.9)
        I_ = (band * 0.9 + cur * 0.5 * rays) * aur
        arr = arr + I_[..., None] * np.array(AUR, float) * 0.85 + (cur * rays * aur * (y < c - 0.08))[..., None] * np.array(MAG, float) * 0.35
    im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(im, (0, 0))
    if day < 0.6: img.alpha_composite(_stars(seed) if day == 0 else _fade(_stars(seed), 1 - day / 0.6))

def _fade(lay, a):
    l2 = lay.copy(); l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a))); return l2

def snowfield(img, y0, seed=1, lit=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for li, (amp, off, col) in enumerate(((60, seed, (150, 185, 220)), (34, seed + 2, SNOWC))):
        yb = y0 + li * 60
        pts = [(P(-10), P(H))] + [(P(x), P(yb - amp * (0.5 + 0.5 * math.sin(x / 190 + off)))) for x in range(0, W + 40, 30)] + [(P(W + 10), P(H))]
        d.polygon(pts, fill=_shade(col, lit) + (255,))

def pines(d, y0, seed=1, lit=1.0):
    r = np.random.RandomState(seed)
    for j in range(9):
        x = 40 + j * 125 + r.rand() * 40; s = 0.6 + r.rand() * 0.5; yb = y0 + r.rand() * 20
        c = _shade((20, 60, 70), lit)
        for k in range(3):
            w_ = (60 - k * 15) * s; top = yb - (70 + k * 45) * s
            d.polygon([(P(x - w_), P(yb - k * 40 * s)), (P(x + w_), P(yb - k * 40 * s)), (P(x), P(top - 30 * s))], fill=c + (255,))
            d.polygon([(P(x - w_ * 0.5), P(top + 8 * s)), (P(x + w_ * 0.5), P(top + 8 * s)), (P(x), P(top - 30 * s))], fill=_shade(SNOWC, lit) + (255,))

def izba(img, x, y, s, t, lit=1.0, smoke=True):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(x - 110 * s), P(y - 110 * s), P(x + 110 * s), P(y)], fill=_shade(WOOD, lit) + (255,))
    for k in range(6): d.line([P(x - 110 * s), P(y - 110 * s + k * 20 * s), P(x + 110 * s), P(y - 110 * s + k * 20 * s)], fill=_shade((70, 40, 25), lit) + (255,), width=I(3 * s))
    d.polygon([(P(x - 140 * s), P(y - 105 * s)), (P(x + 140 * s), P(y - 105 * s)), (P(x), P(y - 210 * s))], fill=_shade((80, 50, 40), lit) + (255,))
    d.polygon([(P(x - 150 * s), P(y - 100 * s)), (P(x + 150 * s), P(y - 100 * s)), (P(x + 120 * s), P(y - 125 * s)), (P(x), P(y - 222 * s)), (P(x - 120 * s), P(y - 125 * s))], outline=SNOWC + (255,), width=I(14 * s))
    d.rectangle([P(x + 55 * s), P(y - 230 * s), P(x + 85 * s), P(y - 160 * s)], fill=(60, 40, 35, 255))
    for wx in (-55, 55):
        glow(d, x + wx * s, y - 55 * s, 42 * s, AMBER, 150)
        d.rectangle([P(x + (wx - 26) * s), P(y - 80 * s), P(x + (wx + 26) * s), P(y - 30 * s)], fill=(255, 205, 110, 255))
        d.line([P(x + wx * s), P(y - 80 * s), P(x + wx * s), P(y - 30 * s)], fill=(90, 55, 30, 255), width=I(5 * s))
    if smoke:
        for k in range(6):
            ph = (t * 0.35 + k / 6) % 1
            glow(d, x + 70 * s + 60 * ph * s + 10 * math.sin(t * 2 + k), y - 250 * s - 260 * ph * s, (18 + 40 * ph) * s, (200, 210, 225), int(150 * (1 - ph)))

def bundled(img, x, y, s, t, col=(255, 90, 60), breath=True, arms=0.1, legs=0.1, rot=0):
    figure(img, x, y, s, rot=rot, col=col, arms=arms, legs=legs)
    d = ImageDraw.Draw(img, "RGBA")
    # capucha con piel y bufanda
    d.arc([P(x - 52 * s), P(y - 166 * s), P(x + 52 * s), P(y - 64 * s)], 150, 390, fill=(245, 240, 230, 255), width=I(16 * s))
    d.rounded_rectangle([P(x - 48 * s), P(y - 82 * s), P(x + 48 * s), P(y - 60 * s)], P(10 * s), fill=TEAL + (255,))
    if breath:
        for k in range(4):
            ph = (t * 0.9 + k / 4) % 1
            glow(d, x + 55 * s + 120 * ph * s, y - 95 * s - 40 * ph * s, (10 + 30 * ph) * s, (235, 245, 255), int(170 * (1 - ph)))

def frost_edges(img, k, seed=3):
    if k <= 0: return
    lay = layer(); dl = ImageDraw.Draw(lay); r = np.random.RandomState(seed)
    for j in range(140):
        side = j % 4; p = r.rand()
        x, y = [(p * W, 0), (W, p * H), (p * W, H), (0, p * H)][side]
        L_ = (60 + 260 * r.rand()) * k
        ang = [math.pi / 2, math.pi, -math.pi / 2, 0][side] + (r.rand() - 0.5) * 1.4
        x2, y2 = x + math.cos(ang) * L_, y + math.sin(ang) * L_
        dl.line([P(x), P(y), P(x2), P(y2)], fill=FROST + (200,), width=I(3 + 3 * r.rand()))
        for b in (0.4, 0.7):
            bx, by = x + (x2 - x) * b, y + (y2 - y) * b
            for sgn in (-1, 1):
                a2 = ang + sgn * 0.7
                dl.line([P(bx), P(by), P(bx + math.cos(a2) * L_ * 0.25), P(by + math.sin(a2) * L_ * 0.25)], fill=FROST + (170,), width=I(3))
    g = lay.filter(ImageFilter.GaussianBlur(4)); img.alpha_composite(g); img.alpha_composite(lay)
    img.alpha_composite(Image.new("RGBA", img.size, FROST + (int(40 * k),)))

def sign(img, x, y, txt, t, col=(255, 70, 70)):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(x - 8), P(y + 60), P(x + 8), P(y + 330)], fill=(60, 70, 90, 255))
    d.rounded_rectangle([P(x - 190), P(y - 70), P(x + 190), P(y + 70)], P(18), fill=(12, 14, 22, 255), outline=(120, 140, 170, 255), width=I(6))
    glow(d, x, y, 120, col, 70)
    text(d, (x, y), txt, 96, col, stroke=0)

def flames(d, x, y, s, t):
    glow(d, x, y - 60 * s, 150 * s, FIRE, 170)
    for k, (c, w_, h_) in enumerate(((FIRE, 70, 190), ((255, 180, 40), 48, 140), ((255, 240, 160), 26, 80))):
        pts = []
        for a in range(0, 181, 15):
            rad = math.radians(a)
            fl = 1 + 0.18 * math.sin(t * 13 + a * 0.2 + k)
            px = x - math.cos(rad) * w_ * s
            py = y - math.sin(rad) ** 2.4 * h_ * s * fl
            pts.append((P(px), P(py)))
        pts.append((P(x), P(y - h_ * s * (1.2 + 0.1 * math.sin(t * 9 + k)))))
        d.polygon([pts[0]] + pts[1:7] + [pts[-1]] + pts[7:-1], fill=c + (255,))
    for k in range(2): d.line([P(x - 90 * s), P(y + 10 * s - k * 12 * s), P(x + 90 * s), P(y - 10 * s + k * 14 * s)], fill=(90, 55, 35, 255), width=I(18 * s))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        polar(img, t, 1, aur=1.0, yb=0.27)
        d = ImageDraw.Draw(img, "RGBA")
        pines(d, 1080, 1)
        snowfield(img, 1130, 1)
        izba(img, 230, 1180, 0.8, t)
        izba(img, 930, 1160, 0.6, t + 1)
        sign(img, 640, 800, "-50 °C", t)
        bundled(img, 380, 1160, 0.75, t)
        d = ImageDraw.Draw(img, "RGBA"); snow(d, t, 40, 2, 200)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, AUR, stroke=8)
        pill(img, 540, 440, "PARTE 1 · OYMIAKÓN", 46, t, 0.2, face=FROST)
        stamp(img, "¡EL PUEBLO MÁS FRÍO!", 540, 1290, t, en(0) - 0.8, size=74, face=(40, 130, 220))
    elif i == 1:
        k = clamp((u - 0.2) / 2.8)
        sy = 1060 - 330 * math.sin(math.pi * k)
        day = 0.85 * math.sin(math.pi * k)
        polar(img, t, 2, aur=max(0, 1 - day * 2), day=day)
        d = ImageDraw.Draw(img, "RGBA")
        cx = 140 + 800 * k
        # arco del Sol
        pts = [(P(140 + 800 * s / 30), P(1060 - 330 * math.sin(math.pi * s / 30))) for s in range(31)]
        lay = layer(); ImageDraw.Draw(lay).line(pts, fill=AMBER + (90,), width=I(5)); img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        if 0 < k < 1:
            glow(d, cx, sy, 120, AMBER, 200)
            d.ellipse([P(cx - 55), P(sy - 55), P(cx + 55), P(sy + 55)], fill=(255, 236, 180, 255))
        pines(d, 1060, 2, lit=0.6 + 0.5 * day)
        snowfield(img, 1110, 2, lit=0.5 + 0.5 * day)
        izba(img, 540, 1170, 0.7, t, lit=0.7 + 0.3 * day)
        mins = int(180 * k)
        timechip(img, f"SOL: {mins // 60} H {mins % 60:02d} MIN", t, st(1) + 0.05, y=420, col=AMBER)
        if u > 3.0: stamp(img, "¡Y OTRA VEZ DE NOCHE!", 540, 1300, t, st(1) + 3.0, size=68, face=(30, 40, 90))
    elif i == 2:
        polar(img, t, 3, aur=0.7, yb=0.22)
        d = ImageDraw.Draw(img, "RGBA")
        snowfield(img, 1150, 3)
        # escuela
        d.rectangle([P(560), P(900), P(1000), P(1170)], fill=(170, 70, 60, 255))
        d.polygon([(P(540), P(905)), (P(1020), P(905)), (P(780), P(780))], fill=SNOWC + (255,))
        for wx in (640, 780, 920):
            glow(d, wx, 990, 45, AMBER, 140); d.rectangle([P(wx - 30), P(960), P(wx + 30), P(1020)], fill=(255, 210, 120, 255))
        d.rectangle([P(750), P(1080), P(810), P(1170)], fill=(80, 40, 30, 255))
        text(d, (780, 860), "ESCUELA", 40, WHITE, stroke=5)
        kw = eo(clamp((u - 2.2) / 3.0))
        for j, c in enumerate(((255, 90, 60), (90, 200, 120), (255, 200, 60))):
            bundled(img, 140 + j * 120 + 300 * kw, 1150 + 8 * j, 0.42, t + j, col=c, legs=0.3 * math.sin(t * 8 + j))
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.1) / 1.8))
        thermo(d, 140, 640, max(0.06, 1 - 0.92 * k), "", FROST)
        v = -46 if u < 2.6 else -50
        text(d, (560, 560), f"{int(-46 * k) if u < 2.0 else v} °C", 130, FROST, stroke=9)
        pill(img, 560, 700, "PROMEDIO DE ENERO" if u < 2.6 else "¡Y HAY CLASES!", 46, t, st(2) + (0.6 if u < 2.6 else 2.6), face=TEAL if u < 2.6 else AMBER)
        d = ImageDraw.Draw(img, "RGBA"); snow(d, t, 35, 4, 190)
    elif i == 3:
        polar(img, t, 4, aur=0.8, yb=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        pines(d, 1040, 4, lit=0.8)
        snowfield(img, 1110, 4)
        izba(img, 870, 1150, 0.65, t, smoke=False)
        shake = 3 * math.sin(t * 40)
        car(d, 430, 1090 + shake * 0.3, 1.7, col=(40, 170, 160))
        d.rectangle([P(430 - 75), P(1090 - 106), P(430 + 55), P(1090 - 50)], fill=FROST + (255,))  # parabrisas escarchado
        d.polygon([(P(430 - 160), P(1090 - 48)), (P(430 + 150), P(1090 - 48)), (P(430 + 120), P(1090 - 62)), (P(430 - 120), P(1090 - 62))], fill=SNOWC + (255,))
        for k in range(8):  # humo del escape
            ph = (t * 0.7 + k / 8) % 1
            glow(d, 260 - 260 * ph, 1110 - 120 * ph + 10 * math.sin(t * 3 + k), 20 + 70 * ph, (210, 220, 235), int(200 * (1 - ph)))
        glow(d, 600, 1060, 30, AMBER, 220)  # faro
        pill(img, 540, 420, "MOTOR ENCENDIDO", 52, t, st(3) + 0.2, face=AUR)
        kk = int(clamp(u / 3.6) * 24)
        timechip(img, f"{kk} H SIN APAGAR", t, st(3) + 0.5, y=560, col=AUR)
        stamp(img, "¡NUNCA SE APAGA!", 540, 1300, t, st(3) + 2.6, size=80, face=(220, 60, 60))
    elif i == 4:
        polar(img, t, 5, aur=0.6, yb=0.24)
        d = ImageDraw.Draw(img, "RGBA")
        gy = 820
        d.rectangle([P(0), P(gy), P(W), P(1360)], fill=(70, 95, 125, 255))  # permafrost
        r = np.random.RandomState(4)
        for j in range(60):
            x, y = r.rand() * W, gy + 40 + r.rand() * 480; s_ = 6 + r.rand() * 14
            d.polygon([(P(x), P(y - s_)), (P(x + s_ * 0.7), P(y)), (P(x), P(y + s_)), (P(x - s_ * 0.7), P(y))], fill=FROST + (255,))
        km = eo(clamp((u - 0.8) / 3.2))  # derretido bajo la fogata
        d.chord([P(540 - 230 * (0.4 + 0.6 * km)), P(gy - 220 * km - 20), P(540 + 230 * (0.4 + 0.6 * km)), P(gy + 260 * km + 20)], 0, 180, fill=(110, 70, 45, 255))
        d.rectangle([P(0), P(gy - 30), P(W), P(gy)], fill=SNOWC + (255,))
        d.line([P(0), P(gy), P(W), P(gy)], fill=(150, 185, 220, 255), width=I(6))
        flames(d, 540, gy - 10, 1.1, t)
        glow(d, 540, gy + 60, 200 * km + 40, FIRE, int(120 * km))
        text(d, (540, 1310), "SUELO CONGELADO", 44, FROST, stroke=5)
        bundled(img, 870, gy - 20 - 155 * 0.7, 0.7, t, col=(90, 120, 220), breath=True, arms=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(940), P(gy - 230), P(990), P(gy + 30)], fill=(150, 110, 70, 255), width=I(12))  # pala
        d.polygon([(P(965), P(gy + 10)), (P(1015), P(gy + 10)), (P(1000), P(gy + 70)), (P(980), P(gy + 70))], fill=(170, 180, 190, 255))
        pill(img, 540, 420, "PARA CAVAR UNA TUMBA…", 50, t, st(4) + 0.2, face=FROST)
        stamp(img, "¡FOGATA PRIMERO!", 540, 560, t, st(4) + 2.6, size=80, face=FIRE)
    elif i == 5:
        k = eo(clamp((u - 0.2) / 3.6))
        polar(img, t, 6, aur=1.0, yb=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        snowfield(img, 1170, 6)
        thermo(d, 200, 780, max(0.03, 1 - 0.97 * k), "", (90, 170, 255))
        if k > 0.98:  # el termómetro se agrieta
            d.line([P(185), P(500), P(215), P(560), P(190), P(620), P(220), P(700)], fill=INK + (255,), width=I(5))
        v = -67.7 * k
        text(d, (640, 720), f"{v:.1f} °C", 132, FROST, stroke=10)
        frost_edges(img, k * 0.9)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 620, 880, "RÉCORD · 1933", 52, t, st(5) + 1.0, face=FROST)
        stamp(img, "¡RÉCORD HABITADO!", 540, 1290, t, st(5) + 3.8, size=80, face=(40, 130, 220))
    elif i == 6:
        polar(img, t, 7, aur=1.2, yb=0.36)
        d = ImageDraw.Draw(img, "RGBA")
        pines(d, 1090, 7)
        snowfield(img, 1140, 7)
        izba(img, 820, 1180, 0.75, t)
        bundled(img, 330, 1120, 1.05, t, col=(255, 90, 60), arms=0.9)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (330, 790), "?", 140, AUR, stroke=10)
        pill(img, 540, 410, "¿CUÁNTOS GRADOS BAJO CERO", 48, t, st(6) + 0.1, face=AUR)
        pill(img, 540, 520, "AGUANTARÍAS? DIME EL NÚMERO", 44, t, st(6) + 0.5, face=FROST)
        if t > en(6) - 1.5: pill(img, 540, 1290, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.5, face=(40, 130, 220), fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.0, st(2) + 2.6, st(3) + 2.6, st(4) + 2.6, st(5) + 3.8]
