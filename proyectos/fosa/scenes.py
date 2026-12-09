# FOSA DE LAS MARIANAS (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Look: corte vertical del abismo, verde azulado -> negro, regla de profundidad a la izquierda,
# acentos bioluminiscentes (cian / magenta) y buzo con traje naranja.
TEAL = (40, 230, 210); MAG = (255, 80, 200); SUITC = (255, 146, 44); ROCK = (26, 30, 38)
_AB = {}

def abyss(img, t, dark=0.0, rays=0.0):
    key = round(dark * 20) / 20
    if key not in _AB:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None]; x = np.linspace(-1, 1, Wp)[None, :]
        top = np.array([22, 128, 132.0]) * (1 - key) + np.array([2, 10, 16.0]) * key
        bot = np.array([2, 26, 38.0]) * (1 - key) + np.array([0, 0, 3.0]) * key
        f = np.clip((y - 0.1) / 0.75, 0, 1)[..., None] ** 0.8
        arr = top * (1 - f) + bot * f
        vig = np.clip(1.12 - 0.45 * x ** 2 - 0.2 * (y - 0.45) ** 2, 0.45, 1)[..., None]
        _AB[key] = Image.fromarray(np.clip(arr * vig, 0, 255).astype("uint8")).convert("RGBA")
    img.paste(_AB[key], (0, 0))
    if rays > 0:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(6):
            x0 = 160 + k * 170 + 30 * math.sin(t * 0.7 + k)
            a = int((34 + 20 * math.sin(t * 1.3 + k * 1.7)) * rays)
            dl.polygon([(P(x0 - 30), P(230)), (P(x0 + 30), P(230)), (P(x0 + 140), P(1350)), (P(x0 - 60), P(1350))], fill=(190, 255, 240, a))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(16))))
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(5)
    for k in range(55):  # nieve marina (sube porque nosotros bajamos)
        x = r.rand() * W; sp = 30 + 60 * r.rand()
        y = (r.rand() * 1150 - t * sp) % 1150 + 240
        rr = 1.4 + 2.6 * r.rand()
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(220, 255, 245, int(70 + 80 * r.rand())))

def ftext(img, xy, s, size, col=WHITE, a=255, stroke=6, anchor="mm"):
    if a <= 3: return
    lay = layer(); text(ImageDraw.Draw(lay), xy, s, size, col, 255, anchor=anchor, stroke=stroke)
    place(img, lay, 540, 860, 1.0, 0, a / 255)

def shade(img, a):
    if a <= 0: return
    lay = layer(); ImageDraw.Draw(lay).rectangle([0, P(240), P(W), P(1360)], fill=(0, 0, 0, int(a)))
    img.alpha_composite(lay)

def ruler(img, v, vmax=11000, col=YEL, y0=300, y1=1340, x=74):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([P(x - 8), P(y0), P(x + 8), P(y1)], P(8), fill=(255, 255, 255, 40))
    for k in range(12):
        yy = y0 + (y1 - y0) * k / 11
        d.line([P(x + 10), P(yy), P(x + (34 if k % 2 == 0 else 22)), P(yy)], fill=(255, 255, 255, 120), width=I(3))
    f = clamp(v / vmax); yy = y0 + (y1 - y0) * f
    d.rounded_rectangle([P(x - 8), P(y0), P(x + 8), P(yy)], P(8), fill=col + (255,))
    glow(d, x, yy, 16, col, 160, 5)
    d.ellipse([P(x - 13), P(yy - 13), P(x + 13), P(yy + 13)], fill=WHITE + (255,))
    lay = layer(); dl = ImageDraw.Draw(lay)
    s = f"{int(v):,} m"; fnt = F(BLACK, 46); tw = dl.textlength(s, font=fnt) / K
    dl.rounded_rectangle([P(x + 30), P(yy - 34), P(x + 70 + tw), P(yy + 34)], P(18), fill=(4, 12, 18, 220), outline=col + (255,), width=I(4))
    dl.text((P(x + 50 + tw / 2), P(yy)), s, font=fnt, fill=col + (255,), anchor="mm")
    img.alpha_composite(lay)

def bubbles(d, t, x, y, n=7, a=210):
    for k in range(n):
        yy = y - ((t * 140 + k * 43) % 260); xx = x + 18 * math.sin(k * 2.1 + t * 4)
        rr = 4 + (k % 3) * 4
        d.ellipse([P(xx - rr), P(yy - rr), P(xx + rr), P(yy + rr)], outline=(220, 255, 250, a), width=I(3))

def diver(img, x, y, s, t, rot=0, lamp=0.0, arms=0.7):
    d = ImageDraw.Draw(img, "RGBA")
    if lamp > 0: glow(d, x, y - 120 * s, 150 * s, (255, 240, 180), int(120 * lamp), 6)
    astronaut(img, x, y, s, rot=rot, arms=arms, legs=0.5 + 0.2 * math.sin(t * 3), suitc=SUITC, t=t)
    bubbles(d, t, x + 30 * s, y - 230 * s, a=180)

def trench_walls(d, top=640, bot=1350, gap_top=300, gap_bot=90, col=ROCK):
    cx = 540
    lp = [(0, top), (cx - gap_top - 60, top + 10), (cx - gap_top, top + 90), (cx - gap_top + 70, top + 300), (cx - gap_bot - 30, bot - 200), (cx - gap_bot, bot)]
    rp = [(W, top - 30), (cx + gap_top + 40, top), (cx + gap_top, top + 120), (cx + gap_top - 60, top + 330), (cx + gap_bot + 40, bot - 220), (cx + gap_bot, bot)]
    d.polygon([(P(a), P(b)) for a, b in lp] + [(0, P(bot + 40))], fill=col + (255,))
    d.polygon([(P(a), P(b)) for a, b in rp] + [(P(W), P(bot + 40))], fill=col + (255,))
    d.line([(P(a), P(b)) for a, b in lp], fill=(70, 150, 150, 200), width=I(5))
    d.line([(P(a), P(b)) for a, b in rp], fill=(70, 150, 150, 200), width=I(5))
    d.rectangle([0, P(bot), P(W), P(bot + 60)], fill=col + (255,))

def snailfish(img, x, y, s, t, a=235):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    body = (250, 196, 214); N = 26; top, bot = [], []
    for j in range(N + 1):
        u = j / N; px = x - 300 * s * u
        h = (70 * (1 - u) ** 0.9 + 6) * s
        wy = y + 18 * s * math.sin(t * 5 - u * 5) * u
        top.append((P(px), P(wy - h))); bot.append((P(px), P(wy + h * 0.9)))
    fr = [(P(px), P(py - 22 * s * (1 - j / N) - 10 * s)) for j, (px, py) in enumerate([(a_ / K, b_ / K) for a_, b_ in top])]
    d.polygon(fr + top[::-1], fill=(255, 170, 200, int(a * 0.45)))
    d.polygon(top + bot[::-1], fill=body + (a,))
    d.ellipse([P(x - 60 * s), P(y - 62 * s), P(x + 46 * s), P(y + 58 * s)], fill=(255, 214, 226, a))
    d.ellipse([P(x + 4 * s), P(y - 30 * s), P(x + 24 * s), P(y - 10 * s)], fill=(30, 20, 40, 255))
    d.arc([P(x - 10 * s), P(y + 8 * s), P(x + 40 * s), P(y + 40 * s)], 300, 60, fill=(170, 90, 120, 255), width=I(3 * s))
    for k in range(4):  # órganos visibles (translúcido)
        d.ellipse([P(x - (80 + k * 40) * s), P(y - 8 * s), P(x - (60 + k * 40) * s), P(y + 12 * s)], fill=(230, 120, 160, 150))
    g = lay.filter(ImageFilter.GaussianBlur(P(14))); img.alpha_composite(g); img.alpha_composite(lay)

def everest(d, peak_y, base_y=1340, cx=540, w=330):
    pts = [(cx - w, base_y), (cx - 210, base_y - (base_y - peak_y) * 0.45), (cx - 120, base_y - (base_y - peak_y) * 0.62), (cx - 40, peak_y + 30), (cx, peak_y),
           (cx + 60, peak_y + 60), (cx + 140, base_y - (base_y - peak_y) * 0.55), (cx + 230, base_y - (base_y - peak_y) * 0.4), (cx + w, base_y)]
    d.polygon([(P(a), P(b)) for a, b in pts], fill=(150, 156, 172, 255))
    d.polygon([(P(cx), P(peak_y)), (P(cx + 60), P(peak_y + 60)), (P(cx + 140), P(base_y - (base_y - peak_y) * 0.55)), (P(cx + 40), P(base_y))], fill=(112, 118, 136, 255))
    sh = (base_y - peak_y) * 0.18
    d.polygon([(P(cx - 40), P(peak_y + 30)), (P(cx), P(peak_y)), (P(cx + 60), P(peak_y + 60)), (P(cx + 30), P(peak_y + sh)), (P(cx - 5), P(peak_y + sh * 0.7)), (P(cx - 30), P(peak_y + sh))], fill=(250, 252, 255, 255))

def jumbo(d, x, y, s, col=(235, 240, 250)):
    d.ellipse([P(x - 60 * s), P(y - 11 * s), P(x + 60 * s), P(y + 11 * s)], fill=col + (255,), outline=(20, 24, 34, 255), width=I(2))
    d.polygon([(P(x - 5 * s), P(y)), (P(x - 35 * s), P(y + 42 * s)), (P(x - 20 * s), P(y + 42 * s)), (P(x + 25 * s), P(y))], fill=col + (255,), outline=(20, 24, 34, 255))
    d.polygon([(P(x - 45 * s), P(y)), (P(x - 60 * s), P(y - 28 * s)), (P(x - 50 * s), P(y - 28 * s)), (P(x - 32 * s), P(y))], fill=col + (255,), outline=(20, 24, 34, 255))
    d.ellipse([P(x + 34 * s), P(y - 7 * s), P(x + 50 * s), P(y - 1 * s)], fill=(70, 130, 200, 255))

def trieste(img, x, y, s, t, crack=0.0):
    d = ImageDraw.Draw(img, "RGBA"); OUT = (14, 18, 26, 255)
    d.line([P(x - 30 * s), P(y + 50 * s), P(x - 30 * s), P(y + 120 * s)], fill=(90, 100, 110, 255), width=I(10 * s))
    d.line([P(x + 30 * s), P(y + 50 * s), P(x + 30 * s), P(y + 120 * s)], fill=(90, 100, 110, 255), width=I(10 * s))
    d.rounded_rectangle([P(x - 270 * s), P(y - 70 * s), P(x + 270 * s), P(y + 60 * s)], P(65 * s), fill=(170, 186, 200, 255), outline=OUT, width=I(5))
    d.rounded_rectangle([P(x - 250 * s), P(y - 58 * s), P(x + 250 * s), P(y - 30 * s)], P(14 * s), fill=(205, 218, 228, 255))
    d.rectangle([P(x - 40 * s), P(y - 110 * s), P(x + 40 * s), P(y - 66 * s)], fill=(150, 164, 178, 255), outline=OUT, width=I(4))
    text(d, (x, y + 10 * s), "TRIESTE", int(46 * s), (20, 30, 50), stroke=0)
    gy = y + 175 * s
    d.ellipse([P(x - 70 * s), P(gy - 70 * s), P(x + 70 * s), P(gy + 70 * s)], fill=(70, 78, 92, 255), outline=OUT, width=I(5))
    wx, wy = x + 26 * s, gy + 6 * s
    glow(d, wx, wy, 30 * s, (255, 230, 150), 140, 5)
    d.ellipse([P(wx - 24 * s), P(wy - 24 * s), P(wx + 24 * s), P(wy + 24 * s)], fill=(255, 226, 140, 255), outline=(30, 30, 40, 255), width=I(4))
    if crack > 0:
        rr = np.random.RandomState(3)
        for k in range(6):
            an = k / 6 * 6.283 + 0.4; L_ = 26 * s + 120 * s * crack * (0.6 + 0.4 * rr.rand())
            pts = [(wx, wy)]
            for j in range(1, 5):
                f = j / 4; a2 = an + 0.35 * (rr.rand() - 0.5)
                pts.append((wx + math.cos(a2) * L_ * f, wy + math.sin(a2) * L_ * f))
            d.line([(P(a), P(b)) for a, b in pts], fill=(255, 255, 255, 255), width=I(5))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        abyss(img, t, 0.25, rays=1.0)
        d = ImageDraw.Draw(img, "RGBA")
        trench_walls(d, top=760, bot=1350, gap_top=330, gap_bot=80)
        glow(d, 540, 1330, 120, MAG, 90, 6)
        k = clamp(t / 3.4)
        diver(img, 540 + 40 * math.sin(t * 1.6), 560 + 330 * k * k, 0.62, t, rot=150 * k + 12 * math.sin(t * 2))
        text(d, (540, 300), "SUPONGAMOS QUE…", 80, YEL, stroke=8)
        ftext(img, (560, 1250), "↓  10,935 m  ↓", 58, MAG, a=255 * (0.6 + 0.4 * math.sin(t * 6)))
        ruler(img, 10935 * eo(clamp(t / 3.8)) )
        stamp(img, "EL PUNTO MÁS HONDO", 600, 450, t, en(0) - 0.8, size=62, rot=-5)
    elif i == 1:
        k = eo(clamp(u / (en(1) - st(1))))
        abyss(img, t, 0.25 + 0.75 * k, rays=1 - k)
        d = ImageDraw.Draw(img, "RGBA")
        ruler(img, 1000 * k)
        shade(img, 70 * k)
        diver(img, 560, 780 + 20 * math.sin(t * 2), 0.8, t, rot=8 * math.sin(t), lamp=k)
        if u > 1.2: pill(img, 600, 450, "ZONA DE MEDIANOCHE", 50, t, st(1) + 1.2, face=TEAL, fg=INK)
        ftext(img, (600, 1230), "0 % LUZ SOLAR", 64, WHITE, a=255 * clamp((u - 2.0) / 0.4))
    elif i == 2:
        abyss(img, t, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 600, 820, 300, (120, 40, 110), 70, 7)
        snailfish(img, 760 - 60 * eo(clamp(u / 2.5)), 820 + 20 * math.sin(t * 1.5), 1.25, t)
        snailfish(img, 470 - 40 * clamp(u / 4), 1110, 0.6, t + 1.3, a=170)
        ruler(img, 8000 * eo(clamp(u / 1.2)))
        if u > 1.6: pill(img, 620, 400, "PEZ CARACOL · 8,178 m", 48, t, st(2) + 1.6, face=MAG, fg=WHITE)
    elif i == 3:
        abyss(img, t, 0.8)
        d = ImageDraw.Draw(img, "RGBA")
        sy, by = 330, 1330
        d.line([(P(x), P(sy + 8 * math.sin(x / 50 + t * 2.5))) for x in range(150, W + 20, 20)], fill=(200, 255, 245, 255), width=I(6))
        text(d, (980, sy - 40), "SUPERFICIE", 34, (200, 255, 245), anchor="rm", stroke=4)
        trench_walls(d, top=sy + 60, bot=by, gap_top=420, gap_bot=330, col=(20, 24, 32))
        k = eo(clamp((u - 0.3) / 1.6))
        peak = by - (by - sy) * 8849 / 10935 * k
        everest(d, peak, base_y=by)
        ftext(img, (540, by - 60), "EVEREST · 8,849 m", 44, WHITE, a=255 * k, stroke=5)
        if u > 2.2:
            a = clamp((u - 2.2) / 0.4)
            d.line([P(760), P(sy + 12), P(760), P(peak - 10)], fill=TEAL + (int(255 * a),), width=I(7))
            for yy, sg in ((sy + 12, 1), (peak - 10, -1)):
                d.polygon([(P(760), P(yy)), (P(744), P(yy + 22 * sg)), (P(776), P(yy + 22 * sg))], fill=TEAL + (int(255 * a),))
            pill(img, 860, (sy + peak) / 2 + 4, "+2 KM", 50, t, st(3) + 2.2, face=TEAL)
        ruler(img, 10935, col=MAG)
    elif i == 4:
        abyss(img, t, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        for n in range(50):
            r_, c_ = divmod(n, 10)
            t0 = st(4) + 1.4 + n * 0.035
            a = eo(clamp((t - t0) / 0.3))
            if a <= 0: continue
            jumbo(d, 170 + c_ * 84 + (r_ % 2) * 20, 330 + r_ * 62 - 120 * (1 - a), 0.62)
        ftext(img, (560, 660), "= 50 JUMBOS", 62, YEL, a=255 * clamp((u - 2.6) / 0.3), stroke=7)
        sq = 1 - 0.18 * eo(clamp((u - 0.4) / 1.2))
        diver(img, 560, 1010, 0.62 * sq, t, arms=0.2)
        for k in range(10):
            an = k / 10 * 6.283 + 0.3; r0 = 260 - 30 * abs(math.sin(t * 7)); r1 = 175
            d.line([P(560 + math.cos(an) * r0), P(960 + math.sin(an) * r0), P(560 + math.cos(an) * r1), P(960 + math.sin(an) * r1)], fill=RED + (240,), width=I(12))
            d.polygon([(P(560 + math.cos(an) * (r1 - 14)), P(960 + math.sin(an) * (r1 - 14))),
                       (P(560 + math.cos(an + 0.12) * (r1 + 16)), P(960 + math.sin(an + 0.12) * (r1 + 16))),
                       (P(560 + math.cos(an - 0.12) * (r1 + 16)), P(960 + math.sin(an - 0.12) * (r1 + 16)))], fill=RED + (240,))
        counter(d, lambda v: f"×{int(v):,}", 560, 1270, t, st(4) + 0.2, 1.1, 110, RED, 1000)
    elif i == 5:
        k = eo(clamp(u / 4.6))
        abyss(img, t, 0.5 + 0.5 * k)
        d = ImageDraw.Draw(img, "RGBA")
        trieste(img, 560, 520 + 260 * k, 1.05, t, crack=clamp((u - 4.0) / 0.4))
        ruler(img, 10916 * k, col=YEL)
        pill(img, 560, 330, "1960 · BATISCAFO TRIESTE", 46, t, st(5) + 0.2, face=YEL)
        if u > 1.6: timechip(img, "4 h 47 min", t, st(5) + 1.6, y=1250, col=TEAL)
        if u > 4.0: stamp(img, "¡VENTANA AGRIETADA!", 560, 1135, t, st(5) + 4.0, size=58)
    elif i == 6:
        abyss(img, t, 0.9)
        d = ImageDraw.Draw(img, "RGBA")
        trench_walls(d, top=900, bot=1350, gap_top=340, gap_bot=100, col=(18, 22, 30))
        diver(img, 560, 1050 + 15 * math.sin(t * 2), 0.5, t, lamp=0.8)
        pill(img, 560, 380, "¿HASTA CUÁNTOS", 70, t, st(6) + 0.1, face=YEL)
        pill(img, 560, 500, "METROS BAJARÍAS?", 70, t, st(6) + 0.25, face=YEL)
        for k, (lbl, col) in enumerate((("100 m", TEAL), ("1,000 m", YEL), ("10,935 m", MAG))):
            a = clamp((u - 0.8 - k * 0.25) / 0.3)
            ftext(img, (220 + k * 320, 650), lbl, 52, col, a=255 * a, stroke=6)
        ruler(img, 10935 * eo(clamp(u / 2.5)), col=MAG)
        if t > en(6) - 1.5: pill(img, 560, 780, "SÍGUEME · PARTE 2", 64, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(3) + 1.9, st(4) + 0.4, st(5) + 4.0]
