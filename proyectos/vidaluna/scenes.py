# VIVIR EN LA LUNA — escenas premium (se ejecuta dentro de engine/viral.py)
GR = (150, 152, 160); GD = (96, 98, 108); GL = (200, 202, 210)

def moon_ground(img, t, y0=1100, tint=None, scroll=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(0, P(H))] + [(P(x), P(y0 + 14 * math.sin((x + scroll) / 170) + 8 * math.sin((x + scroll) / 53))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=GR + (255,))
    # franja de luz en el borde
    d.line(pts[1:-1], fill=GL + (255,), width=I(6))
    r = np.random.RandomState(21)
    for k in range(16):
        x = (r.rand() * (W + 400) - scroll) % (W + 400) - 200
        y = y0 + 50 + r.rand() * 320; rw = 40 + 90 * r.rand() * (0.5 + (y - y0) / 400); rh = rw * 0.28
        d.ellipse([P(x - rw), P(y - rh), P(x + rw), P(y + rh)], fill=GD + (255,))
        d.ellipse([P(x - rw * 0.86), P(y - rh * 0.6), P(x + rw * 0.9), P(y + rh * 0.95)], fill=(122, 124, 134, 255))
        d.arc([P(x - rw), P(y - rh), P(x + rw), P(y + rh)], 200, 340, fill=GL + (255,), width=I(4))
    for k in range(40):
        x = r.rand() * W; y = y0 + 30 + r.rand() * 380
        d.ellipse([P(x - 4), P(y - 3), P(x + 4), P(y + 3)], fill=(110, 112, 122, 255))
    if tint:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rectangle([0, P(y0 - 40), P(W), P(H)], fill=tint)
        img.alpha_composite(lay)

def footprint(d, x, y, s=1.0, a=255):
    d.ellipse([P(x - 26 * s), P(y - 44 * s), P(x + 26 * s), P(y + 14 * s)], fill=(78, 80, 90, a))
    d.ellipse([P(x - 22 * s), P(y + 18 * s), P(x + 22 * s), P(y + 48 * s)], fill=(78, 80, 90, a))
    for k in range(4):
        yy = y - 34 * s + k * 13 * s
        d.line([P(x - 18 * s), P(yy), P(x + 18 * s), P(yy)], fill=(120, 122, 132, a), width=I(4 * s))
    d.line([P(x - 14 * s), P(y + 33 * s), P(x + 14 * s), P(y + 33 * s)], fill=(120, 122, 132, a), width=I(4 * s))

def soundwaves(d, x, y, t, crossed=0.0):
    for k in range(3):
        r = 60 + k * 45 + (t * 80) % 45
        d.arc([P(x - r), P(y - r), P(x + r), P(y + r)], -40, 40, fill=WHITE + (int(220 * (1 - crossed * 0.7)),), width=I(9))
    if crossed > 0:
        L_ = 130 * crossed
        d.line([P(x + 50), P(y - L_), P(x + 50 + 2 * L_), P(y + L_)], fill=RED + (255,), width=I(18))

def earth_moon_ruler(img, d, t, u):
    put_sphere(img, 200, 800, 120, t * 0.2)
    gap = eo(clamp((u - 0.2) / 3.0))
    mx = 760 + 120 * gap
    put_sphere(img, mx, 800, 52, 0.4, kind="moon", light=(-0.7, -0.2, 0.7), atmo=(200, 200, 220))
    y = 960
    d.line([P(200), P(y), P(mx), P(y)], fill=WHITE + (230,), width=I(8))
    for xx in (200, mx): d.line([P(xx), P(y - 24), P(xx), P(y + 24)], fill=WHITE + (230,), width=I(8))
    d.polygon([(P(mx + 30), P(y)), (P(mx), P(y - 22)), (P(mx), P(y + 22))], fill=YEL + (255,))
    text(d, ((200 + mx) / 2, y + 60), "384.400 KM", 54, WHITE)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 0)
        put_sphere(img, 830, 560, 110, t * 0.25)
        k = eo(clamp(t / (en(0) - 0.6)))
        put_sphere(img, 540, 1520 - 120 * k, 560, 0.3 + t * 0.03, kind="moon", light=(-0.6, -0.5, 0.62), atmo=(200, 205, 220))
        land = en(0) - 0.9
        ax, ay = 300 + 240 * k, 520 + 300 * k
        if t > land: ay = 820 + 0 * t
        astronaut(img, ax, ay + 6 * math.sin(t * 3), 0.52, rot=-20 * (1 - k), arms=0.4, legs=0.3)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 300, 1290, "384.400 KM", 56, t, 1.0, face=CYAN)
        if t > land: stamp(img, "¡TE MUDAS!", 760, 1290, t, land, size=74, rot=6)
    elif i == 1:
        sky(img, t, 1, 0.1)
        put_sphere(img, 850, 420, 80, t * 0.2)
        moon_ground(img, t, 1120)
        per = 2.2; ph = (u % per) / per
        h = 4 * ph * (1 - ph)
        ay = 1000 - 560 * h
        sh = 1 - 0.5 * h
        d.ellipse([P(540 - 90 * sh), P(1120), P(540 + 90 * sh), P(1150)], fill=(60, 62, 70, 200))
        astronaut(img, 540, ay, 0.62, arms=0.3 + 0.6 * h, legs=0.2 + 0.4 * h, rot=8 * math.sin(ph * 6.28))
        if h > 0.05:
            for k in range(5):
                d.line([P(470 + k * 35), P(ay + 150), P(470 + k * 35), P(ay + 150 + 90 * h)], fill=WHITE + (110,), width=I(5))
        counter(d, lambda v: f"÷{max(1, int(v))}", 270, 420, t, st(1) + 0.3, 1.2, 130, YEL, 6)
        pill(img, 270, 560, "GRAVEDAD 1/6", 46, t, st(1) + 0.6, face=CYAN)
        if u > 2.6: stamp(img, "¡SÚPER SALTO!", 640, 1260, t, st(1) + 2.6, size=70, rot=-5)
    elif i == 2:
        sky(img, t, 2, 0.15)
        moon_ground(img, t, 1080)
        hk = eo(clamp((u - 0.2) / 1.6))
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rectangle([0, P(250), P(W / 2), P(1360)], fill=(255, 110, 30, int(90 * hk)))
        dl.rectangle([P(W / 2), P(250), P(W), P(1360)], fill=(40, 140, 255, int(90 * hk)))
        img.alpha_composite(lay)
        d.line([P(540), P(250), P(540), P(1360)], fill=WHITE + (200,), width=I(6))
        thermo(d, 120, 900, 0.2 + 0.75 * hk, "", RED)
        thermo(d, 960, 900, 0.92 - 0.8 * hk, "", CYAN)
        counter(d, lambda v: f"+{int(v)}°C", 290, 400, t, st(2) + 0.3, 1.6, 104, YEL, 100)
        counter(d, lambda v: f"-{int(v)}°C", 790, 400, t, st(2) + 1.8, 1.6, 104, CYAN, 170)
        text(d, (290, 510), "AL SOL", 54, WHITE);
        if u > 1.8: text(d, (790, 510), "SOMBRA", 54, WHITE)
        astronaut(img, 540, 960, 0.5, arms=0.9 + 0.1 * math.sin(t * 8), legs=0.3, rot=4 * math.sin(t * 10))
        if u > 3.4: stamp(img, "¡270° DE DIFERENCIA!", 540, 1260, t, st(2) + 3.4, size=62, rot=-4)
    elif i == 3:
        k = clamp(u / 3.6)
        night = clamp((k - 0.5) / 0.15)
        sky(img, t, 0, 0.1 + 0.4 * night)
        moon_ground(img, t, 1120)
        if night < 1:
            an = math.pi * (1 - min(1, k / 0.55))
            sx, sy = 540 + 380 * math.cos(an), 1000 - 560 * math.sin(an)
            glow2(img, sx, sy, 90, (255, 240, 200), 200, 8)
            d.ellipse([P(sx - 60), P(sy - 60), P(sx + 60), P(sy + 60)], fill=(255, 250, 225, 255))
        # barra de 29 días
        x0, x1, y = 110, 970, 1240
        d.rounded_rectangle([P(x0), P(y - 34), P(x1), P(y + 34)], P(34), fill=(20, 20, 34, 255), outline=WHITE + (255,), width=I(4))
        mid = (x0 + x1) / 2
        f = k
        d.rounded_rectangle([P(x0 + 6), P(y - 28), P(x0 + 6 + (min(f, 0.5) / 0.5) * (mid - x0 - 6)), P(y + 28)], P(28), fill=YEL + (255,))
        if f > 0.5: d.rounded_rectangle([P(mid), P(y - 28), P(mid + ((f - 0.5) / 0.5) * (x1 - 6 - mid)), P(y + 28)], P(28), fill=(70, 80, 200, 255))
        text(d, ((x0 + mid) / 2, y - 80), "14 DÍAS DE LUZ", 40, YEL)
        if f > 0.5: text(d, ((mid + x1) / 2, y - 80), "14 DE NOCHE", 40, CYAN)
        dia = 1 + int(28.5 * k)
        timechip(img, f"DÍA {dia}", t, st(3) + 0.1, y=420, col=YEL)
        if u > 3.0: stamp(img, "¡1 DÍA ≈ 1 MES!", 540, 640, t, st(3) + 3.0, size=72, rot=5)
    elif i == 4:
        sky(img, t, 1, 0.35)
        put_sphere(img, 820, 440, 90, t * 0.2)
        glow2(img, 220, 420, 60, (255, 245, 215), 220, 8)
        d.ellipse([P(180), P(380), P(260), P(460)], fill=(255, 250, 230, 255))
        moon_ground(img, t, 1140)
        astronaut(img, 420, 900, 0.75, arms=0.95, legs=0.3, rot=3 * math.sin(t * 14))
        cr = eo(clamp((u - 2.2) / 0.5))
        soundwaves(d, 560, 760, t, cr)
        pill(img, 540, 1290, "SIN AIRE = SIN SONIDO", 50, t, st(4) + 2.2, face=(30, 30, 50), fg=WHITE)
        if u > 0.5: pill(img, 760, 620, "CIELO NEGRO DE DÍA", 40, t, st(4) + 0.5, face=YEL)
        if u > 3.4: stamp(img, "¡SILENCIO!", 760, 1060, t, st(4) + 3.4, size=74, rot=-6)
    elif i == 5:
        sky(img, t, 2, 0.2)
        put_sphere(img, 880, 380, 70, t * 0.2)
        moon_ground(img, t, 900)
        # módulo de descenso estilizado
        lx, ly = 250, 860
        d.polygon([(P(lx - 90), P(ly)), (P(lx + 90), P(ly)), (P(lx + 70), P(ly - 90)), (P(lx - 70), P(ly - 90))], fill=(220, 180, 70, 255), outline=(30, 30, 30, 255))
        d.polygon([(P(lx - 60), P(ly - 90)), (P(lx + 60), P(ly - 90)), (P(lx + 40), P(ly - 170)), (P(lx - 40), P(ly - 170))], fill=(210, 212, 220, 255), outline=(30, 30, 30, 255))
        for sx in (-1, 1): d.line([P(lx + sx * 80), P(ly - 10), P(lx + sx * 130), P(ly + 60)], fill=(60, 60, 70, 255), width=I(10))
        n = int(clamp(u / 2.6) * 12)
        for k in range(n):
            fx = 400 + k * 50 + (22 if k % 2 else -22); fy = 980 + k * 22
            footprint(d, fx, fy, 0.75 + 0.3 * k / 12)
        for k in range(6):
            x = (k * 230 + u * 160) % 1300 - 100
            d.line([P(x), P(500 + k * 40), P(x + 140), P(500 + k * 40)], fill=WHITE + (60,), width=I(6))
        pill(img, 300, 420, "SIN VIENTO", 48, t, st(5) + 0.4, face=CYAN)
        pill(img, 540, 760, "APOLO · 1969", 54, t, st(5) + 1.8, face=YEL)
        if u > 3.4: stamp(img, "¡SIGUEN AHÍ!", 640, 1280, t, st(5) + 3.4, size=74, rot=-5)
    elif i == 6:
        sky(img, t, 0)
        earth_moon_ruler(img, d, t, u)
        pill(img, 540, 420, "+3.8 CM / AÑO", 64, t, st(6) + 0.3, face=YEL)
        share_plane(img, t, st(6) + 3.0, y=1150)
        if t > en(6) - 1.4: text(d, (540, 1290), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

IMPACT_LIST = [en(0) - 0.9, st(1) + 2.6, st(2) + 3.4, st(3) + 3.0, st(4) + 2.2, st(5) + 3.4]
