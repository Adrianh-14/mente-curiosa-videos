# SIN OCÉANOS — "¿Qué pasaría si…?" (se ejecuta dentro de engine/viral.py)
# Paleta: atardecer cálido (melocotón / coral) + agua turquesa + fondo marino terracota
# (distinta del cobalto/magenta de Neptuno y de la noche polar de Antártida)
TURQ = (40, 200, 210); TURQ2 = (20, 120, 150); PEACH = (255, 190, 130); CORALC = (255, 105, 90)
TERRA = (176, 92, 58); TERRA2 = (128, 62, 44); TERRA3 = (92, 44, 34); SANDC = (236, 196, 140); MINT = (120, 240, 190)
LAVA = (255, 120, 40)

_SB = {}
def sunset_bg(img, t, dim=0.0, hz=0.42):
    key = (round(dim, 2), hz)
    if key not in _SB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([12, 34, 58.0]); mid = np.array([150, 80, 110.0]); bot = np.array([255, 178, 120.0])
        f1 = np.clip(y / hz, 0, 1)
        arr = top * (1 - f1 ** 1.6)[..., None] + mid * (f1 ** 1.6)[..., None]
        f2 = np.clip((y - hz * 0.75) / (hz * 0.5), 0, 1)
        arr = arr * (1 - f2)[..., None] + bot * f2[..., None]
        sunr = np.exp(-((x * 1.0 - 0.35) ** 2 * 6 + ((y - hz) * 3.2) ** 2 * 6))
        arr = arr + sunr[..., None] * np.array([255, 160, 80.0]) * 0.7
        arr = arr * (1 - dim)
        r = np.random.RandomState(4); stl = np.zeros((h, w))
        for k in range(160):
            sx, sy = int(r.rand() * w), int(r.rand() * h * hz * 0.7); stl[sy, sx] = 0.5 + 0.5 * r.rand()
        arr = arr + stl[..., None] * np.array([255, 240, 230.0]) * 0.8
        _SB[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_SB[key], (0, 0))

def floor_y(x, ridge=1.0):
    """perfil del fondo marino en corte: plataformas a los lados, llanura abisal, dorsal al centro"""
    if x < 140: y = 640 + 10 * math.sin(x / 30)
    elif x < 300: y = 640 + (1150 - 640) * eo((x - 140) / 160)
    elif x > 940: y = 640 + 10 * math.sin(x / 30)
    elif x > 790: y = 1150 - (1150 - 640) * eo((x - 790) / 150)
    else: y = 1150 + 12 * math.sin(x / 23) + 8 * math.sin(x / 9)
    rg = math.exp(-((x - 540) / 95) ** 2) * 330 * ridge
    jag = 18 * abs(math.sin(x / 14)) * math.exp(-((x - 540) / 110) ** 2) * ridge
    return y - rg - jag

def section(img, level, t, ridge=1.0, rift=0.0, wet=1.0):
    """corte del océano: agua turquesa hasta 'level' y fondo terracota encima"""
    if level < 1370:
        wl = layer(); dw = ImageDraw.Draw(wl, "RGBA")
        pts = [(P(x), P(level + 6 * math.sin(x / 50 + t * 3))) for x in range(0, W + 10, 10)]
        dw.polygon(pts + [(P(W), P(H)), (0, P(H))], fill=TURQ2 + (235,))
        # luz en el agua
        for k in range(6):
            yy = level + 40 + k * 70
            if yy < 1370: dw.line([P(0), P(yy), P(W), P(yy)], fill=(80, 220, 230, 26), width=I(30))
        dw.line(pts, fill=(200, 255, 250, 255), width=I(6))
        img.alpha_composite(wl)
    tl = layer(); dt = ImageDraw.Draw(tl, "RGBA")
    pts = [(P(x), P(floor_y(x, ridge))) for x in range(0, W + 6, 6)]
    dt.polygon([(0, P(H))] + pts + [(P(W), P(H))], fill=TERRA + (255,))
    pts2 = [(P(x), P(floor_y(x, ridge) + 60 + 10 * math.sin(x / 40))) for x in range(0, W + 6, 6)]
    dt.polygon([(0, P(H))] + pts2 + [(P(W), P(H))], fill=TERRA2 + (255,))
    pts3 = [(P(x), P(floor_y(x, ridge) + 150 + 14 * math.sin(x / 60 + 1))) for x in range(0, W + 6, 6)]
    dt.polygon([(0, P(H))] + pts3 + [(P(W), P(H))], fill=TERRA3 + (255,))
    dt.line(pts, fill=SANDC + (255,), width=I(5))
    # costas verdes con árboles
    for xs in (40, 100, 990, 1050):
        dt.ellipse([P(xs - 26), P(600), P(xs + 26), P(648)], fill=(60, 150, 90, 255))
    img.alpha_composite(tl)
    if rift > 0:
        d = ImageDraw.Draw(img, "RGBA")
        y0 = floor_y(540, ridge)
        glow(d, 540, y0 + 10, 40 + 10 * math.sin(t * 6), LAVA, int(200 * rift))
        d.line([P(540), P(y0 + 4), P(536), P(y0 + 60), P(544), P(y0 + 130)], fill=(255, 210, 120, int(255 * rift)), width=I(7))

def ship(d, x, y, s, rot=0, col=(240, 80, 70)):
    a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
    def Q(px, py): return (P(x + (px * ca - py * sa) * s), P(y + (px * sa + py * ca) * s))
    d.polygon([Q(-150, -40), Q(150, -40), Q(110, 30), Q(-120, 30)], fill=col + (255,))
    d.polygon([Q(-150, -40), Q(150, -40), Q(146, -26), Q(-146, -26)], fill=(255, 255, 255, 255))
    d.polygon([Q(-60, -40), Q(60, -40), Q(50, -100), Q(-50, -100)], fill=(245, 240, 230, 255))
    for k in range(3):
        cx_, cy_ = Q(-30 + k * 30, -72); d.ellipse([cx_ - P(8 * s), cy_ - P(8 * s), cx_ + P(8 * s), cy_ + P(8 * s)], fill=(70, 120, 170, 255))
    d.polygon([Q(10, -100), Q(40, -100), Q(36, -150), Q(14, -150)], fill=(40, 40, 50, 255))

def cfish(d, x, y, s, t, col=(255, 160, 60), flop=0.0):
    a = math.radians(30 * math.sin(t * 14) * flop); ca, sa = math.cos(a), math.sin(a)
    def Q(px, py): return (P(x + (px * ca - py * sa) * s), P(y + (px * sa + py * ca) * s))
    d.polygon([Q(-60, 0), Q(-100, -30), Q(-100, 30)], fill=col + (255,))
    d.polygon([Q(65 * math.cos(k / 12 * 6.283) - 5, 34 * math.sin(k / 12 * 6.283)) for k in range(12)], fill=col + (255,))
    d.line([Q(-10, -30), Q(-10, 30)], fill=(255, 255, 255, 200), width=I(6 * s))
    ex, ey = Q(33, -5); d.ellipse([ex - P(9 * s), ey - P(9 * s), ex + P(9 * s), ey + P(9 * s)], fill=(255, 255, 255, 255)); d.ellipse([ex - P(4 * s), ey - P(4 * s), ex + P(4 * s), ey + P(4 * s)], fill=INK + (255,))

_DRY = {}
def dry_tex():
    if "dry" not in TEX:
        if "earth" not in TEX: TEX["earth"] = make_tex("earth")
        e = TEX["earth"].copy()
        oc = (e[..., 2] > e[..., 0] + 50) & (e[..., 2] > e[..., 1] + 10)
        n = (e[..., 2] - 150) / 120.0
        dry = np.stack([150 + 50 * n, 85 + 30 * n, 55 + 20 * n], -1)
        TEX["dry"] = np.clip(np.where(oc[..., None], dry, e), 0, 255)

def earth_mix(img, cx, cy, R, rot, k):
    """Tierra azul -> Tierra seca (k 0..1)"""
    dry_tex()
    if k < 0.99: put_sphere(img, cx, cy, R, rot, "earth")
    if k > 0.01:
        lay = layer(); put_sphere(lay, cx, cy, R, rot, "dry", atmo=(255, 170, 110)); place(img, lay, cx, cy, 1.0, 0, k)

def drop(d, x, y, s, fill_k, col=TURQ):
    """gota grande que se vacía (fill_k 1 llena -> 0 vacía)"""
    pts = []
    for k in range(60):
        a = k / 59 * 2 * math.pi
        r = 1.0
        px = math.sin(a) * 120 * r; py = -math.cos(a) * 120
        if py < 0: px *= (1 + py / 120) ** 0.9 if py < -40 else 1
        pts.append((px, py))
    poly = []
    for k in range(40):
        a = math.pi * (k / 39)
        poly.append((math.sin(a + math.pi / 2) * 0 + 0, 0))
    # forma de gota simple: círculo + punta
    d.ellipse([P(x - 120 * s), P(y - 60 * s), P(x + 120 * s), P(y + 180 * s)], fill=(255, 255, 255, 60), outline=WHITE + (255,), width=I(8))
    d.polygon([(P(x - 100 * s), P(y)), (P(x), P(y - 190 * s)), (P(x + 100 * s), P(y))], fill=(255, 255, 255, 60), outline=None)
    d.line([P(x - 104 * s), P(y + 4 * s), P(x), P(y - 190 * s), P(x + 104 * s), P(y + 4 * s)], fill=WHITE + (255,), width=I(8))
    # contenido
    top = y + 180 * s - 240 * s * fill_k
    for yy in range(int(top), int(y + 176 * s), 4):
        dy = yy - (y + 60 * s)
        half = math.sqrt(max(0, (116 * s) ** 2 - dy ** 2))
        d.line([P(x - half), P(yy), P(x + half), P(yy)], fill=col + (255,), width=I(5))

def bubble(d, x, y, r, col=(210, 250, 255), a=255, lab=""):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=col + (int(a * 0.35),), outline=col + (a,), width=I(5))
    d.arc([P(x - r * 0.7), P(y - r * 0.7), P(x + r * 0.2), P(y + r * 0.2)], 190, 250, fill=(255, 255, 255, a), width=I(5))
    if lab: text(d, (x, y), lab, int(r * 0.7), WHITE, a=a, stroke=4)

def chest(d, x, y, s, t):
    glow(d, x, y - 40 * s, 120 * s, (255, 220, 120), 120)
    d.rounded_rectangle([P(x - 90 * s), P(y - 60 * s), P(x + 90 * s), P(y + 40 * s)], P(10 * s), fill=(130, 76, 40, 255), outline=(60, 30, 16, 255), width=I(5))
    d.pieslice([P(x - 90 * s), P(y - 120 * s), P(x + 90 * s), P(y - 0 * s)], 180, 360, fill=(150, 90, 48, 255), outline=(60, 30, 16, 255), width=I(5))
    for xx in (-60, 60): d.rectangle([P(x + (xx - 8) * s), P(y - 110 * s), P(x + (xx + 8) * s), P(y + 40 * s)], fill=(230, 190, 80, 255))
    d.rectangle([P(x - 14 * s), P(y - 70 * s), P(x + 14 * s), P(y - 40 * s)], fill=(240, 210, 90, 255))
    for k in range(5):
        a = int(140 + 110 * math.sin(t * 4 + k * 1.7))
        if a > 150: glow(d, x - 70 * s + k * 35 * s, y - 110 * s - 20 * math.sin(k), 8, (255, 255, 220), a)

def wave_sea(d, y, t, col=TURQ):
    pts = [(P(x), P(y + 10 * math.sin(x / 70 + t * 2.5) + 5 * math.sin(x / 23 - t * 3))) for x in range(0, W + 10, 10)]
    d.polygon(pts + [(P(W), P(H)), (0, P(H))], fill=col + (255,))
    d.line(pts, fill=(220, 255, 250, 255), width=I(6))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        sunset_bg(img, t, 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        # remolino gigante que se traga el océano
        cx, cy = 540, 860
        vl = layer(); dv = ImageDraw.Draw(vl, "RGBA")
        dv.ellipse([P(cx - 420), P(cy - 420), P(cx + 420), P(cy + 420)], fill=TURQ2 + (255,))
        for k in range(26):
            r0 = 420 - k * 15
            a0 = t * (160 + k * 12) + k * 30
            dv.arc([P(cx - r0), P(cy - r0), P(cx + r0), P(cy + r0)], a0, a0 + 200, fill=(120 + k * 4, 230, 235, 120 + k * 4), width=I(6))
        dv.ellipse([P(cx - 70), P(cy - 70), P(cx + 70), P(cy + 70)], fill=(6, 20, 30, 255))
        img.alpha_composite(vl)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, cx, cy, 60, (10, 40, 60), 200)
        # barco y peces arrastrados en espiral
        for k, (r0, ph, sc) in enumerate(((330, 0.0, 0.55), (250, 2.2, 0.45), (180, 4.0, 0.4))):
            ang = t * (1.3 + k * 0.4) + ph
            rr = r0 - 20 * (t % 3)
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.95
            if k == 0: ship(d, x, y, sc, rot=math.degrees(ang) + 90)
            else: cfish(d, x, y, sc * 1.4, t, col=(255, 160, 60) if k == 1 else (255, 220, 80), flop=1)
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, YEL, stroke=8)
        pill(img, 540, 420, "VACIARAS LOS OCÉANOS", 58, t, 0.15, face=TURQ, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡SIN UNA GOTA!", 540, 1220, t, en(0) - 0.8, size=78, rot=-5, face=CORALC)
    elif i == 1:
        sunset_bg(img, t, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.3) / 2.6))
        earth_mix(img, 300, 820, 210, t * 0.35, k)
        d = ImageDraw.Draw(img, "RGBA")
        drop(d, 790, 780, 1.0, 1 - 0.96 * k)
        counter(d, lambda v: f"-{int(v)} %", 790, 1080, t, st(1) + 0.3, 2.6, 104, YEL, 96)
        if u > 1.2: pill(img, 300, 1120, "PLANETA AZUL → MARRÓN", 38, t, st(1) + 1.2, face=SANDC, fg=INK)
        if u > 2.2: pill(img, 790, 1210, "DE TODA EL AGUA", 40, t, st(1) + 2.2, face=TURQ, fg=INK)
    elif i == 2:
        sunset_bg(img, t, 0.2)
        k = eo(clamp((u - 0.1) / 3.0))
        level = 600 + (1200 - 600) * k
        section(img, level, t, ridge=0.0)
        d = ImageDraw.Draw(img, "RGBA")
        # barco que baja con el agua y queda varado
        sy = min(level - 30, 1122)
        ship(d, 620, sy, 0.6, rot=0 if level < 1140 else 14 * eo(clamp((level - 1140) / 40)))
        # peces que saltan en el fondo
        if level > 1100:
            for j, x in enumerate((380, 470, 720)):
                cfish(d, x, 1128 - 20 * abs(math.sin(t * 7 + j)), 0.45, t, col=(255, 150 + j * 30, 70), flop=1)
        # regla de profundidad
        d.line([P(200), P(600), P(200), P(level)], fill=YEL + (255,), width=I(8))
        d.polygon([(P(200), P(level + 6)), (P(182), P(level - 26)), (P(218), P(level - 26))], fill=YEL + (255,))
        counter(d, lambda v: f"{int(v):,} M".replace(",", ","), 540, 340 + 0, t, st(2) + 0.1, 3.0, 100, YEL, 3700)
        if u > 2.6: pill(img, 540, 470, "PROFUNDIDAD MEDIA", 46, t, st(2) + 2.6, face=TURQ, fg=INK)
    elif i == 3:
        sunset_bg(img, t, 0.1)
        g = eo(clamp((u - 0.1) / 1.4))
        section(img, 1400, t, ridge=g, rift=clamp((u - 1.0) / 0.6))
        d = ImageDraw.Draw(img, "RGBA")
        # la dorsal recorre el mundo: mini globo con línea que se dibuja
        cx, cy, R = 850, 420 + 0, 0
        counter(d, lambda v: f"{int(v):,} KM", 540, 340, t, st(3) + 0.6, 3.4, 104, YEL, 65000)
        if u > 1.4: pill(img, 540, 470, "LA CORDILLERA MÁS LARGA", 46, t, st(3) + 1.4, face=LAVA, fg=WHITE)
        # figura humana diminuta para escala
        figure(img, 760, 1110, 0.18, col=(80, 200, 255))
        if u > 2.8: stamp(img, "¡ESCONDIDA BAJO EL MAR!", 540, 1260, t, st(3) + 2.8, size=52, rot=-4, face=CORALC)
    elif i == 4:
        sunset_bg(img, t, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        base = 1300; sc = 760 / 10211
        g = eo(clamp((u - 0.2) / 2.2))
        # Everest
        he = 8849 * sc * eo(clamp((u - 0.1) / 1.2))
        ml = layer(); dm = ImageDraw.Draw(ml, "RGBA")
        dm.polygon([(P(90), P(base)), (P(300), P(base - he)), (P(510), P(base))], fill=(120, 130, 150, 255))
        dm.polygon([(P(300 - 0.18 * 210), P(base - he * 0.82)), (P(300), P(base - he)), (P(300 + 0.18 * 210), P(base - he * 0.82))], fill=(250, 250, 255, 255))
        # Mauna Kea (volcán ancho)
        hm = 10211 * sc * g
        dm.polygon([(P(560), P(base)), (P(760), P(base - hm)), (P(880), P(base - hm)), (P(1060), P(base))], fill=TERRA + (255,))
        dm.polygon([(P(640), P(base)), (P(760), P(base - hm)), (P(800), P(base - hm)), (P(700), P(base))], fill=TERRA2 + (255,))
        dm.rectangle([0, P(base - 4), P(W), P(H)], fill=TERRA3 + (255,))
        dm.line([0, P(base - 4), P(W), P(base - 4)], fill=SANDC + (255,), width=I(5))
        img.alpha_composite(ml)
        d = ImageDraw.Draw(img, "RGBA")
        # antiguo nivel del mar (Mauna Kea: 4,207 m sobre el mar)
        sea = base - (10211 - 4207) * sc
        for x in range(540, 1080, 40): d.line([P(x), P(sea), P(x + 22), P(sea)], fill=(140, 240, 255, 255), width=I(5))
        text(d, (890, sea - 26), "ANTES: EL MAR", 28, (140, 240, 255), stroke=4)
        if u > 0.6: text(d, (300, base - he - 46), "EVEREST 8,849 M", 34, WHITE, stroke=5)
        if g > 0.05: text(d, (820, base - hm - 46), f"MAUNA KEA {int(10211 * g):,} M", 34, YEL, stroke=5)
        figure(img, 300, base - 18, 0.12, col=CORALC)
        if u > 2.6: stamp(img, "¡MÁS ALTO QUE EL EVEREST!", 540, 340, t, st(4) + 2.6, size=54, rot=-4, face=CORALC)
    elif i == 5:
        sunset_bg(img, t, 0.55)
        d = ImageDraw.Draw(img, "RGBA")
        # 10 burbujas de oxígeno: 5 explotan
        for k in range(10):
            row, col = divmod(k, 5)
            x = 160 + col * 190; y = 560 + row * 190 + 12 * math.sin(t * 2 + k)
            gone = k >= 5 and u > 1.4 + (k - 5) * 0.25
            if not gone: bubble(d, x, y, 72, MINT if k < 5 else (210, 250, 255), 255, "O₂")
            else:
                pq = clamp((u - 1.4 - (k - 5) * 0.25) / 0.35)
                if pq < 1:
                    for j in range(8):
                        a = j / 8 * 6.28; rr = 72 + 60 * pq
                        d.line([P(x + math.cos(a) * rr * 0.7), P(y + math.sin(a) * rr * 0.7), P(x + math.cos(a) * rr), P(y + math.sin(a) * rr)], fill=(210, 250, 255, int(255 * (1 - pq))), width=I(6))
        figure(img, 540, 1010, 0.62, col=CORALC, arms=0.9 if u > 1.6 else 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"-{int(v)} %", 540, 340, t, st(5) + 1.4, 1.6, 110, CORALC, 50)
        if u > 2.0: pill(img, 540, 1180, "DEL OXÍGENO QUE RESPIRAS", 46, t, st(5) + 2.0, face=MINT, fg=INK)
        if u > 3.2: stamp(img, "¡LO PRODUCE EL MAR!", 540, 1290, t, st(5) + 3.2, size=54, rot=4, face=CORALC)
    elif i == 6:
        sunset_bg(img, t, 0.3)
        section(img, 1400, t, ridge=0.25)
        d = ImageDraw.Draw(img, "RGBA")
        ship(d, 790, 1095, 0.55, rot=18, col=(120, 70, 60))
        chest(d, 360, 1150, 0.9, t)
        text(d, (360, 980 - 10 * math.sin(t * 3)), "?", 120, YEL, stroke=8)
        text(d, (540, 330), "¿QUÉ ENCONTRARÍAS", 76, WHITE, stroke=9)
        text(d, (540, 430), "TÚ AHÍ ABAJO?", 92, YEL, stroke=9)
        if t < en(6) - 1.5: pill(img, 540, 590, "DIME 1 PALABRA", 64, t, st(6) + 0.6, face=TURQ, fg=INK)
        else: pill(img, 540, 590, "SÍGUEME PARA MÁS", 64, t, en(6) - 1.5, face=CORALC, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(2) + 3.0, st(3) + 2.8, st(4) + 2.6, st(5) + 3.2]
