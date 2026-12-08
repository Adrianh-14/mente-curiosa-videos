# MERCURIO (Parte 3) — escenas premium (se ejecuta dentro de engine/viral.py)
MG = (150, 145, 140); HOT = (255, 110, 40); ICE = (170, 220, 255)

def big_sun(img, x, y, r, t, a=1.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    for k in range(8, 0, -1):
        rr = r * (1 + k * 0.32)
        dl.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(255, 190 - k * 8, 70, int(34 * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(P(r * 0.18 + 4)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    for k, c in enumerate(((255, 170, 50), (255, 205, 90), (255, 235, 160), (255, 252, 225))):
        rr = r * (1 - k * 0.16)
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=c + (int(255 * a),))
    for k in range(14):
        an = k / 14 * 6.283 + t * 0.25
        d.line([P(x + math.cos(an) * r * 1.12), P(y + math.sin(an) * r * 1.12), P(x + math.cos(an) * r * (1.35 + 0.08 * math.sin(t * 3 + k))), P(y + math.sin(an) * r * (1.35 + 0.08 * math.sin(t * 3 + k)))], fill=(255, 225, 120, int(200 * a)), width=I(max(4, r * 0.05)))

def space_bg(img, t, v=0, dark=0.45):
    sky(img, t, v, dark)
    # sin atmósfera: cielo negro, quitar el horizonte azul
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    for k in range(12):
        y0 = 1000 + k * 80
        dl.rectangle([0, P(y0), P(W), P(y0 + 80)], fill=(4, 4, 10, min(255, 60 + k * 18)))
    img.alpha_composite(lay)

def merc_ground(img, t, y0=1120, heat=0.0, cold=0.0, seed=5):
    d = ImageDraw.Draw(img, "RGBA")
    base = np.array(MG, float)
    base = base * (1 - 0.45 * heat) + np.array(HOT, float) * 0.45 * heat
    base = base * (1 - 0.5 * cold) + np.array((80, 110, 160), float) * 0.5 * cold
    c0 = tuple(int(v) for v in base); c1 = tuple(int(v * 0.72) for v in base); c2 = tuple(min(255, int(v * 1.18)) for v in base)
    pts = [(0, P(H))] + [(P(x), P(y0 + 14 * math.sin(x / 150 + seed) + 7 * math.sin(x / 37))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=c0 + (255,))
    r = np.random.RandomState(seed)
    for k in range(13):  # cráteres
        x = r.rand() * W; y = y0 + 50 + r.rand() * 330; w = 40 + 110 * r.rand() * (0.6 + (y - y0) / 400); h = w * 0.28
        d.ellipse([P(x - w), P(y - h), P(x + w), P(y + h)], fill=c1 + (255,))
        d.chord([P(x - w), P(y - h), P(x + w), P(y + h)], 200, 340, fill=c2 + (255,))
        d.ellipse([P(x - w * 0.8), P(y - h * 0.55), P(x + w * 0.8), P(y + h * 0.75)], fill=tuple(int(v * 0.6) for v in base) + (255,))
    if heat > 0:  # calor que brilla
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(7):
            yy = y0 - 10 + k * 14
            ph = t * 6 + k
            dl.line([(P(x), P(yy + 6 * math.sin(x / 40 + ph))) for x in range(0, W + 30, 30)], fill=(255, 160, 80, int(90 * heat)), width=I(5))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(4))))
    if cold > 0:  # escarcha
        for k in range(40):
            x = r.rand() * W; y = y0 + 20 + r.rand() * 400
            d.ellipse([P(x - 6), P(y - 3), P(x + 6), P(y + 3)], fill=ICE + (int(220 * cold),))

def lead_block(img, x, y, melt):
    d = ImageDraw.Draw(img, "RGBA")
    OUT = (20, 20, 26, 255)
    h = 150 * (1 - 0.85 * melt); w = 120 + 140 * melt
    d.ellipse([P(x - w - 10), P(y - 26 - 6 * melt), P(x + w + 10), P(y + 26)], fill=OUT)
    d.ellipse([P(x - w), P(y - 22), P(x + w), P(y + 20)], fill=(160, 168, 182, 255))
    if h > 8:
        d.rounded_rectangle([P(x - 120 + 30 * melt - 8), P(y - h - 8), P(x + 120 - 30 * melt + 8), P(y + 4)], P(18 + 30 * melt), fill=OUT)
        d.rounded_rectangle([P(x - 120 + 30 * melt), P(y - h), P(x + 120 - 30 * melt), P(y)], P(14 + 30 * melt), fill=(140, 148, 162, 255))
        d.rounded_rectangle([P(x - 100 + 30 * melt), P(y - h + 12), P(x - 40), P(y - h + 30)], P(8), fill=(210, 216, 228, 255))
    for k in range(int(5 * melt)):
        dx = -80 + k * 40
        d.ellipse([P(x + dx - 10), P(y - h + 10), P(x + dx + 10), P(y - h + 10 + 60 * melt)], fill=(150, 158, 172, 255))
    if melt < 0.5: text(d, (x, y - h / 2 - 6), "PLOMO", 44, WHITE, stroke=5)
    else: text(d, (x, y - 70), "PLOMO", 44, WHITE, stroke=5)

def bar(img, y, label, val, frac, col, t, t0, unit="días"):
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    f = eo(clamp((t - t0) / 1.4))
    text(d, (110, y - 76), label, 60, WHITE, anchor="lm")
    d.rounded_rectangle([P(110), P(y - 34), P(970), P(y + 42)], P(38), fill=(10, 10, 22, 255), outline=(255, 255, 255, 60), width=I(3))
    d.rounded_rectangle([P(110), P(y - 34), P(110 + 860 * max(0.08, frac * f)), P(y + 42)], P(38), fill=col + (255,))
    text(d, (970, y - 76), f"{int(val * f)} {unit}", 60, col, anchor="rm")

def bepi(img, x, y, s, rot=0):
    lay = layer(); d = ImageDraw.Draw(lay)
    OUT = (18, 18, 26, 255)
    # panel solar largo
    d.rectangle([P(x - 330 * s), P(y - 34 * s), P(x - 70 * s), P(y + 34 * s)], fill=OUT)
    d.rectangle([P(x - 322 * s), P(y - 26 * s), P(x - 78 * s), P(y + 26 * s)], fill=(40, 70, 160, 255))
    for k in range(1, 6):
        xx = x - 322 * s + k * 244 * s / 6
        d.line([P(xx), P(y - 26 * s), P(xx), P(y + 26 * s)], fill=(120, 160, 230, 255), width=I(3 * s))
    d.line([P(x - 322 * s), P(y), P(x - 78 * s), P(y)], fill=(120, 160, 230, 255), width=I(3 * s))
    # cuerpo
    d.rounded_rectangle([P(x - 80 * s), P(y - 70 * s), P(x + 80 * s), P(y + 70 * s)], P(10 * s), fill=OUT)
    d.rounded_rectangle([P(x - 72 * s), P(y - 62 * s), P(x + 72 * s), P(y + 62 * s)], P(8 * s), fill=(230, 200, 110, 255))
    d.rectangle([P(x - 72 * s), P(y - 10 * s), P(x + 72 * s), P(y + 10 * s)], fill=(200, 165, 80, 255))
    # antena
    d.line([P(x + 30 * s), P(y - 62 * s), P(x + 70 * s), P(y - 130 * s)], fill=OUT, width=I(8 * s))
    d.chord([P(x + 20 * s), P(y - 180 * s), P(x + 130 * s), P(y - 100 * s)], 150, 330, fill=(235, 235, 240, 255), outline=OUT, width=I(5 * s))
    # radiador
    d.rectangle([P(x + 80 * s), P(y - 40 * s), P(x + 200 * s), P(y + 40 * s)], fill=OUT)
    d.rectangle([P(x + 88 * s), P(y - 32 * s), P(x + 192 * s), P(y + 32 * s)], fill=(220, 224, 236, 255))
    if rot: lay = lay.rotate(rot, center=(P(x), P(y)), resample=Image.BICUBIC)
    img.alpha_composite(lay)

def follow_pill(img, t, t0, n=4):
    pill(img, 540, 1250, f"→ SÍGUEME · PARTE {n} MAÑANA", 40, t, t0, face=CYAN)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        space_bg(img, t, 0, 0.2)
        big_sun(img, 880, 720, 105, t)
        put_sphere(img, 470, 1200, 400, t * 0.03, kind="moon", atmo=(190, 180, 170), light=(0.55, -0.6, 0.6))
        k = eo(clamp(t / (en(0) - 0.8)))
        cx, cy = 620 - 160 * k, 560 + 200 * k
        if t > en(0) - 0.8:
            kk = eo(clamp((t - en(0) + 0.8) / 0.8)); cy += 70 * kk
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, cx, cy + 40, 40 + 30 * k, (255, 150, 60), int(110 * k))
        capsule(d, cx, cy, 0.7, heat=k)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 240, 470, "PARTE 3", 58, t, 0.3, face=RED, fg=WHITE)
        pill(img, 240, 570, "MERCURIO", 58, t, 1.0, face=(200, 195, 190))
        follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡ATERRIZA!", 700, 1060, t, en(0) - 0.8, size=80, rot=-6)
    elif i == 1:
        space_bg(img, t, 1, 0.3)
        k = eo(clamp((u - 0.6) / 1.8))
        r = 75 + 155 * k
        big_sun(img, 540, 640, r, t)
        merc_ground(img, t, 1130, heat=0.2)
        astronaut(img, 260, 1040, 0.5, arms=0.95, legs=0.15, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        if u < 1.0: pill(img, 540, 400, "DESDE LA TIERRA", 50, t, st(1) + 0.1, face=CYAN)
        else: pill(img, 540, 400, "DESDE MERCURIO", 50, t, st(1) + 1.0, face=YEL)
        counter(d, lambda v: f"×{v:.1f}" if v < 2.95 else "×3", 840, 990, t, st(1) + 0.6, 1.8, 110, YEL, 3)
        if u > 2.9: stamp(img, "¡3 VECES MÁS GRANDE!", 540, 1300, t, st(1) + 2.9, size=62, rot=-4)
    elif i == 2:
        space_bg(img, t, 2, 0.3)
        big_sun(img, 820, 380, 190, t)
        hk = eo(clamp((u - 0.2) / 2.0))
        merc_ground(img, t, 1090, heat=hk)
        hot = layer(); hot.paste((255, 90, 20, int(60 * hk)), (0, 0, hot.width, hot.height)); img.alpha_composite(hot)
        lead_block(img, 690, 1190, eo(clamp((u - 2.0) / 1.8)))
        d = ImageDraw.Draw(img, "RGBA")
        thermo(d, 180, 760, 0.15 + 0.8 * hk, "", RED)
        counter(d, lambda v: f"{int(v)} °C", 560, 660, t, st(2) + 0.2, 2.0, 130, YEL, 430)
        if u > 3.2: stamp(img, "¡SE DERRITE!", 540, 1310, t, st(2) + 3.2, size=80, rot=5)
    elif i == 3:
        space_bg(img, t, 1, 0.55)
        ck = eo(clamp((u - 0.2) / 2.0))
        merc_ground(img, t, 1110, cold=ck)
        astronaut(img, 720 + 3 * math.sin(t * 40) * ck, 1010, 0.58, arms=0.2, legs=0.05, t=t)
        if ck > 0.3:
            fr = layer(); df = ImageDraw.Draw(fr, "RGBA")
            for k in range(12):
                a = k * 0.52 + 0.3; rr = 140 + 20 * math.sin(k * 3)
                df.line([P(720 + math.cos(a) * rr * 0.6), P(980 + math.sin(a) * rr), P(720 + math.cos(a) * (rr + 40) * 0.6), P(980 + math.sin(a) * (rr + 40))], fill=ICE + (int(230 * ck),), width=I(6))
            img.alpha_composite(fr)
        d = ImageDraw.Draw(img, "RGBA")
        thermo(d, 180, 760, 0.9 - 0.8 * ck, "", CYAN)
        counter(d, lambda v: f"-{int(v)} °C", 580, 560, t, st(3) + 0.2, 2.0, 130, CYAN, 180)
        if u > 2.4: pill(img, 580, 760, "SIN AIRE = SIN CALOR", 46, t, st(3) + 2.4, face=WHITE)
        if u > 3.3: stamp(img, "¡CONGELADO!", 540, 1310, t, st(3) + 3.3, size=80, rot=-5)
    elif i == 4:
        space_bg(img, t, 0, 0.4)
        merc_ground(img, t, 1180)
        # el Sol cruza el cielo lentísimo
        sx = 180 + 720 * clamp(u / 6.0) * 0.18
        big_sun(img, sx, 1060 - 140 * math.sin(clamp(u / 6.0) * 0.6), 70, t)
        bar(img, 520, "1 DÍA", 176, 1.0, YEL, t, st(4) + 0.3)
        bar(img, 760, "1 AÑO", 88, 0.5, CYAN, t, st(4) + 2.0)
        if u > 3.6: stamp(img, "¡DÍA MÁS LARGO QUE EL AÑO!", 540, 1310, t, st(4) + 3.6, size=54, rot=-4)
    elif i == 5:
        space_bg(img, t, 2, 0.25)
        big_sun(img, 150, 330, 80, t)
        put_sphere(img, 540, 1330, 470, t * 0.03, kind="moon", atmo=(190, 180, 170), light=(-0.55, -0.6, 0.6))
        k = eo(clamp(u / 1.6))
        an = -0.6 + 0.5 * u
        bx, by = 540 + 300 * math.cos(an) * (1.6 - 0.6 * k), 650 + 60 * math.sin(an)
        bepi(img, bx, by, 0.85, rot=-8 + 6 * math.sin(t))
        pill(img, 540, 400, "BEPICOLOMBO · ESA + JAXA", 48, t, st(5) + 0.2, face=YEL)
        timechip(img, "2018 → 2026", t, st(5) + 1.4, y=520, col=GREEN)
        if u > 2.6: stamp(img, "¡LLEGÓ: NOV 2026!", 540, 1300, t, st(5) + 2.6, size=70, rot=4)
    elif i == 6:
        space_bg(img, t, 0, 0.2)
        big_sun(img, 870, 320, 110, t)
        put_sphere(img, 540, 720, 260, t * 0.03, kind="moon", atmo=(190, 180, 170), light=(0.55, -0.6, 0.6))
        pill(img, 540, 410, "¿TÚ AGUANTARÍAS?", 56, t, st(6) + 0.2, face=YEL)
        share_plane(img, t, st(6) + 1.6, y=1040)
        if t > en(6) - 1.8: pill(img, 540, 1320, "SÍGUEME · PARTE 4", 60, t, en(6) - 1.8, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.9, st(2) + 3.2, st(3) + 3.3, st(4) + 3.6, st(5) + 2.6]
