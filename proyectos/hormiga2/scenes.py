# HORMIGA 2 (Parte 2: lluvia y depredadores) — reutiliza los dibujos de la Parte 1
exec(open(os.path.join(ROOT, "hormiga", "scenes.py"), encoding="utf-8").read(), globals())
BLUE = (60, 160, 255)

def rain(img, t, n=70, a=150, seed=3, speed=1.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(seed)
    for j in range(n):
        x = r.rand() * W; ln = 40 + 50 * r.rand(); v = (1400 + 600 * r.rand()) * speed
        y = (r.rand() * 1700 + t * v) % 1700 - 200
        dl.line([P(x), P(y), P(x - 8), P(y + ln)], fill=(210, 235, 255, a), width=I(4))
    img.alpha_composite(lay)

def drop_fall(img, x, y, r):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    dl.polygon([(P(x), P(y - r * 1.9)), (P(x - r * 0.9), P(y - r * 0.4)), (P(x + r * 0.9), P(y - r * 0.4))], fill=(150, 210, 255, 140))
    dl.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(150, 210, 255, 140), outline=(225, 245, 255, 235), width=I(6))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(x - r * 0.55), P(y - r * 0.55), P(x - r * 0.25), P(y - r * 0.25)], fill=(255, 255, 255, 255))

def splash(img, x, y, k, s=1.0):
    if k <= 0 or k >= 1: return
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); a = int(230 * (1 - k))
    R = 60 + 360 * k
    dl.ellipse([P(x - R * s), P(y - R * 0.22 * s), P(x + R * s), P(y + R * 0.22 * s)], outline=(220, 240, 255, a), width=I(10))
    for j in range(12):
        an = math.pi + j * math.pi / 11
        rr = R * 0.9 * s; px = x + math.cos(an) * rr; py = y + math.sin(an) * rr * 0.9 - 60 * math.sin(k * math.pi)
        dl.ellipse([P(px - 16), P(py - 16), P(px + 16), P(py + 16)], fill=(200, 230, 255, a))
    img.alpha_composite(lay)

def desert_bg(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(0, 1920, 20):
        f = k / 1920; c = (int(255 - 40 * f), int(200 - 70 * f), int(120 - 60 * f))
        d.rectangle([0, P(k), P(W), P(k + 20)], fill=c + (255,))
    glow2(img, 820, 380, 130, (255, 245, 200), 200, 6)
    d = ImageDraw.Draw(img, "RGBA")
    for j, (yy, col) in enumerate([(1000, (240, 180, 100)), (1150, (225, 160, 85)), (1290, (205, 140, 70))]):
        pts = [(P(x), P(yy + 50 * math.sin(x / 230 + j * 1.7))) for x in range(0, 1101, 20)] + [(P(W), P(H)), (0, P(H))]
        d.polygon(pts, fill=col + (255,))
    for k in range(5):  # calor
        y = 900 + k * 40
        d.line([(P(x), P(y + 6 * math.sin(x / 40 + t * 6 + k))) for x in range(0, 1081, 20)], fill=(255, 255, 255, 40), width=I(3))

def silver_ant(img, x, y, s, t, walk=3.0):
    global ANT, ANT2
    a0, a1 = ANT, ANT2
    ANT, ANT2 = (190, 195, 205), (240, 244, 250)
    ant(img, x, y, s, t, walk=walk)
    ANT, ANT2 = a0, a1
    glow2(img, x + 20 * s, y - 40 * s, 60 * s, (255, 255, 255), 120, 4)

def trapjaw(img, x, y, s, t, open_k):
    ant(img, x - 120 * s, y + 40 * s, s, t, walk=0.0)
    d = ImageDraw.Draw(img, "RGBA"); OUT = (40, 14, 10, 255)
    hx, hy = x + 0 * s, y + 25 * s  # punta de la cabeza
    for side in (-1, 1):
        ang = side * (0.08 + 0.9 * open_k)
        ln = 210 * s
        ex = hx + math.cos(ang) * ln; ey = hy + math.sin(ang) * ln
        d.line([P(hx), P(hy), P(ex), P(ey)], fill=OUT, width=I(22 * s))
        d.line([P(hx), P(hy), P(ex), P(ey)], fill=ANT + (255,), width=I(12 * s))
        tx = ex - side * math.sin(ang) * 0; ty = ey
        d.line([P(ex), P(ey), P(ex - 20 * s), P(ey - side * 45 * s)], fill=OUT, width=I(16 * s))

def dragonfly(img, x, y, s, t, rot=0):
    lay = Image.new("RGBA", (I(900 * s), I(700 * s)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay, "RGBA")
    cx, cy = 450 * s, 350 * s
    def Q(a, b): return (P(cx + a * s), P(cy + b * s))
    fl = 22 * math.sin(t * 40)
    for wx, wy, ln in ((-40, -10, 380), (40, -10, 340)):
        for side in (-1, 1):
            dl.ellipse([Q(wx - 50, wy + side * 10), Q(wx + 50, wy + side * (ln + fl))] if side > 0 else [Q(wx - 50, wy - ln - fl), Q(wx + 50, wy - 10)], fill=(210, 240, 255, 110), outline=(240, 250, 255, 200), width=I(4 * s))
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))
    d = ImageDraw.Draw(img, "RGBA")
    def R(a, b): return (P(x + a * s), P(y + b * s))
    for k in range(8):
        c = (40, 150, 120) if k % 2 else (30, 110, 100)
        d.ellipse([R(-110 - k * 40 - 24, -18), R(-110 - k * 40 + 24, 18)], fill=c + (255,))
    d.ellipse([R(-110, -48), R(80, 48)], fill=(40, 170, 140, 255), outline=(20, 60, 50, 255), width=I(5 * s))
    d.ellipse([R(70, -70), R(200, 70)], fill=(40, 170, 140, 255), outline=(20, 60, 50, 255), width=I(5 * s))
    for sy in (-1, 1):
        d.ellipse([R(110, sy * 60 - 40), R(200, sy * 60 + 40)] if False else [R(110, -66 if sy < 0 else 6), R(205, -6 if sy < 0 else 66)], fill=(200, 40, 50, 255))
        d.ellipse([R(150, -50 if sy < 0 else 18), R(170, -30 if sy < 0 else 38)], fill=(255, 220, 220, 230))

def follow_pill(img, t, t0):
    pill(img, 540, 1255, "→ SÍGUEME · PARTE 3 MAÑANA", 40, t, t0, face=CYAN)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        garden_bg(img, t, 0.35)
        blades(img, t, 1420, 12, 420, seed=7)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        ant(img, 760, 1245, 0.42, t, walk=0.6)
        figure(img, 440, 1225, 0.36, col=BLUE, arms=0.2 + 0.7 * clamp((u - 2.0) / 0.6), t=t)
        rain(img, t, int(10 + 60 * clamp(u / 3.0)), 160)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 540, 470, "PARTE 2 · TAMAÑO: 2 MM", 50, t, 0.3, face=YEL)
        if u > 1.0: follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡EMPIEZA A LLOVER!", 540, 720, t, en(0) - 0.8, size=74, rot=-5)
    elif i == 1:
        garden_bg(img, t, 0.5)
        blades(img, t, 1420, 9, 300, seed=3)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        rain(img, t, 40, 110)
        figure(img, 300, 1255, 0.12, col=BLUE, arms=1.0, t=t)
        k = clamp((u - 0.3) / 1.6)
        drop_fall(img, 650, 420 + 600 * eo(k), 70 + 120 * eo(k))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (300, 1160), "TÚ", 40, WHITE, stroke=5)
        counter(d, lambda v: f"×{int(v)}", 300, 520, t, st(1) + 0.4, 1.6, 140, YEL, 50)
        text(d, (300, 620), "TU PESO", 44, WHITE)
        if u > 2.3: pill(img, 540, 1340 - 50, "≈ ROCAS DE 3 TONELADAS", 50, t, st(1) + 2.3, face=RED, fg=WHITE)
        if u > 3.3: stamp(img, "¡50 VECES TU PESO!", 540, 760, t, st(1) + 3.3, size=72, rot=5)
    elif i == 2:
        garden_bg(img, t, 0.45)
        blades(img, t, 1420, 8, 260, seed=12)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        rain(img, t, 30, 100)
        if u < 2.2:
            k = clamp(u / 2.0)
            fx, fy = 540, 560 + 380 * k
            figure(img, fx, fy, 0.3, rot=20 * math.sin(t * 6), col=BLUE, arms=1.0, legs=0.6)
            drop_fall(img, fx, fy - 150, 90)
            pill(img, 540, 380, "EN EL AIRE: TE EMPUJA", 50, t, st(2) + 0.2, face=GREEN)
        else:
            k = clamp((u - 2.2) / 0.5)
            figure(img, 540, 1245, 0.3, col=BLUE, arms=1.0, t=t)
            if k < 1: drop_fall(img, 540, 700 + 500 * k, 120)
            splash(img, 540, 1290, clamp((u - 2.7) / 1.2), 1.0)
            if u > 2.7:
                lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
                dl.ellipse([P(380), P(1180), P(700), P(1300)], fill=(150, 210, 255, 150)); img.alpha_composite(lay)
            pill(img, 540, 380, "EN EL SUELO: TE APLASTA", 50, t, st(2) + 2.2, face=RED, fg=WHITE)
        if u > 2.8: stamp(img, "¡SPLASH!", 540, 700, t, st(2) + 2.8, size=100, rot=-6)
    elif i == 3:
        desert_bg(img, t)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, 18, (255, 255, 255), dirx=-1, a=170)
        bob = 8 * math.sin(t * 30)
        silver_ant(img, 560, 1180 + bob, 0.75, t, walk=4.0)
        figure(img, 590, 1020 + bob, 0.26, col=BLUE, arms=1.0, legs=0.5 + 0.4 * math.sin(t * 20), rot=-10)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 330, "HORMIGA PLATEADA · SAHARA", 46, t, st(3) + 0.2, face=YEL)
        counter(d, lambda v: f"{int(v)} KM/H", 540, 540, t, st(3) + 0.8, 2.4, 130, WHITE, 700)
        if u > 1.6: pill(img, 540, 670, "108 CUERPOS / SEGUNDO", 46, t, st(3) + 1.6, face=CYAN)
        if u > 3.6: stamp(img, "¡VELOCIDAD DE AVIÓN!", 540, 820, t, st(3) + 3.6, size=70, rot=5)
    elif i == 4:
        garden_bg(img, t, 0.3, 0.2)
        blades(img, t, 1420, 9, 300, seed=8)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        ph = (u - 0.8) % 1.6
        snap = u > 0.8 and ph < 0.12
        ok = 0.0 if snap else (1.0 if u < 0.8 else clamp((ph - 0.12) / 0.8))
        trapjaw(img, 520, 1000, 1.25, t, ok)
        figure(img, 900, 1240, 0.26, col=BLUE, arms=1.0, legs=0.4 + 0.5 * math.sin(t * 18), rot=8)
        d = ImageDraw.Draw(img, "RGBA")
        if snap:
            for k in range(10):
                an = k * 0.628; glow(d, 790 + math.cos(an) * 110, 1025 + math.sin(an) * 110, 16, YEL, 200, 3)
        pill(img, 540, 330, "HORMIGA MANDÍBULA DE TRAMPA", 44, t, st(4) + 0.2, face=YEL)
        counter(d, lambda v: f"{int(v)} KM/H", 540, 520, t, st(4) + 1.0, 2.0, 130, WHITE, 230)
        if u > 3.6: stamp(img, "¡SNAP!", 540, 700, t, st(4) + 3.6, size=110, rot=-6)
    elif i == 5:
        garden_bg(img, t, 0.1, 0.25)
        blades(img, t, 1420, 12, 480, seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.3) / 3.2))
        fx = 820 - 120 * k; fy = 1120 - 300 * k
        dx = 200 + (fx - 230 - 200) * k; dy = 700 + (fy - 30 - 700) * k
        dragonfly(img, dx, dy + 14 * math.sin(t * 5), 0.85, t)
        figure(img, fx, fy, 0.42, col=BLUE, arms=1.0, legs=0.4 + 0.5 * math.sin(t * 16), rot=-15)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 330, "LIBÉLULA", 54, t, st(5) + 0.2, face=CYAN)
        counter(d, lambda v: f"{int(v)}%", 540, 480, t, st(5) + 0.8, 2.0, 140, YEL, 95)
        if u > 3.4: stamp(img, "¡TE ATRAPA!", 540, 1220, t, st(5) + 3.4, size=86, rot=5)
    elif i == 6:
        garden_bg(img, t, 0.2, 0.4)
        blades(img, t, 1420, 12, 420, seed=7)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        leaf(d, 540, 920, 300, 80)
        d.line([P(540), P(920), P(540), P(1290)], fill=(60, 120, 50, 255), width=I(14))
        rain(img, t, 30, 90)
        ant(img, 720, 1240, 0.4, t, walk=0.3)
        figure(img, 420, 1225, 0.36, col=BLUE, arms=0.5, wave=True, t=t)
        pill(img, 540, 380, "¿SOBREVIVIRÍAS?", 60, t, st(6) + 0.3, face=YEL)
        share_plane(img, t, st(6) + 1.6, y=620)
        if t > en(6) - 2.0: pill(img, 540, 1320, "SÍGUEME · PARTE 3", 60, t, en(6) - 2.0, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.3, st(2) + 2.8, st(3) + 3.6, st(4) + 3.6, st(5) + 3.4]
