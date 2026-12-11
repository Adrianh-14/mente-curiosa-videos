# POZO SUPERPROFUNDO DE KOLA (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Look: corte geológico de capas de roca (ocre -> siena -> rojo incandescente), cielo ártico
# arriba con nieve, medidor de profundidad a la DERECHA, acentos hielo (cian claro) y lima.
ICE = (150, 228, 255); LIME = (190, 255, 90); LAVA = (255, 118, 40); SAND = (236, 196, 120)
SUIT = (40, 190, 170); STEEL = (120, 128, 140)
_SB = {}

def _rockcol(z):
    # z: 0 superficie .. 1 (12 km). granito gris-ocre -> siena -> rojo
    stops = [(0.0, (120, 104, 92)), (0.3, (150, 104, 66)), (0.6, (140, 66, 40)), (0.85, (120, 34, 24)), (1.0, (150, 30, 12))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if z <= b:
            f = (z - a) / (b - a)
            return tuple(int(ca[k] * (1 - f) + cb[k] * f) for k in range(3))
    return stops[-1][1]

def strata(img, t, depth, y0=240, glowk=0.0):
    """capas que suben al bajar. depth en metros (0..12262)."""
    d = ImageDraw.Draw(img, "RGBA")
    BH = 70; off = (depth / 12262) * 3000
    first = int((off) // BH) - 1
    for n in range(max(0, first), max(0, first) + 24):
        yy = y0 + n * BH - off
        if yy > 1400: break
        z = clamp((n * BH) / 3000 + 0.0)
        c = _rockcol(z)
        sh = 0.86 + 0.14 * ((n * 37) % 5) / 4
        c = tuple(int(v * sh) for v in c)
        top = [(P(x), P(yy + 10 * math.sin(x / 120 + n * 1.7))) for x in range(0, W + 60, 60)]
        bot = [(P(x), P(yy + BH + 10 * math.sin(x / 120 + (n + 1) * 1.7))) for x in range(W + 60, -60, -60)]
        d.polygon(top + bot, fill=c + (255,))
        d.line(top, fill=(0, 0, 0, 60), width=I(3))
        r = np.random.RandomState(n % 97 + 7)
        for k in range(9):
            x = r.rand() * W; y = yy + 12 + r.rand() * (BH - 24); rr = 3 + 7 * r.rand()
            d.ellipse([P(x - rr), P(y - rr * 0.6), P(x + rr), P(y + rr * 0.6)], fill=tuple(min(255, int(v * 1.25)) for v in c) + (255,))
    if glowk > 0:
        lay = layer(); dl = ImageDraw.Draw(lay)
        for k in range(8):
            dl.rectangle([0, P(1350 - k * 60), P(W), P(1400)], fill=LAVA + (int(26 * glowk),))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(30))))

def shaft(img, x=540, y0=240, y1=1360, w=96, t=0, heat=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([P(x - w / 2 - 10), P(y0), P(x + w / 2 + 10), P(y1)], fill=(30, 22, 20, 255))
    d.rectangle([P(x - w / 2), P(y0), P(x + w / 2), P(y1)], fill=(8, 6, 8, 255))
    for sx in (-1, 1):
        d.line([P(x + sx * w / 2), P(y0), P(x + sx * w / 2), P(y1)], fill=(200, 200, 210, 150), width=I(4))
    for k in range(int((y1 - y0) / 90) + 2):
        yy = y0 + ((k * 90 + t * 260) % (y1 - y0 + 90)) - 45
        d.line([P(x - w / 2), P(yy), P(x + w / 2), P(yy)], fill=(255, 255, 255, 30), width=I(2))
    if heat > 0: glow(d, x, y1 - 40, 140, LAVA, int(140 * heat), 6)

def depth_meter(img, v, vmax=12262, col=LIME, y0=300, y1=1330, x=1010):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([P(x - 9), P(y0), P(x + 9), P(y1)], P(9), fill=(0, 0, 0, 120))
    for k in range(13):
        yy = y0 + (y1 - y0) * k / 12
        d.line([P(x - 12), P(yy), P(x - (34 if k % 3 == 0 else 22)), P(yy)], fill=(255, 255, 255, 140), width=I(3))
    f = clamp(v / vmax); yy = y0 + (y1 - y0) * f
    d.rounded_rectangle([P(x - 9), P(y0), P(x + 9), P(yy)], P(9), fill=col + (255,))
    glow(d, x, yy, 18, col, 170, 5)
    d.ellipse([P(x - 14), P(yy - 14), P(x + 14), P(yy + 14)], fill=WHITE + (255,))
    lay = layer(); dl = ImageDraw.Draw(lay)
    s = f"-{int(v):,} m"; fnt = F(BLACK, 44); tw = dl.textlength(s, font=fnt) / K
    dl.rounded_rectangle([P(x - 70 - tw), P(yy - 33), P(x - 28), P(yy + 33)], P(16), fill=(18, 10, 8, 225), outline=col + (255,), width=I(4))
    dl.text((P(x - 49 - tw / 2), P(yy)), s, font=fnt, fill=col + (255,), anchor="mm")
    img.alpha_composite(lay)

def arctic(img, t, gy=560):
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(30):
        f = k / 29; yy = 240 + (gy - 240) * f
        c = (int(40 + 120 * f), int(70 + 130 * f), int(120 + 110 * f))
        d.rectangle([0, P(yy), P(W), P(yy + (gy - 240) / 29 + 2)], fill=c + (255,))
    # aurora suave
    lay = layer(); dl = ImageDraw.Draw(lay)
    pts = [(P(x), P(330 + 40 * math.sin(x / 160 + t * 0.8))) for x in range(-40, W + 80, 40)]
    dl.line(pts, fill=(120, 255, 180, 120), width=I(40))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(24))))
    # colinas y nieve
    d.polygon([(0, P(gy - 60)), (P(200), P(gy - 120)), (P(420), P(gy - 50)), (P(700), P(gy - 140)), (P(900), P(gy - 70)), (P(W), P(gy - 110)), (P(W), P(gy)), (0, P(gy))], fill=(200, 222, 238, 255))
    d.rectangle([0, P(gy - 12), P(W), P(gy + 8)], fill=(245, 250, 255, 255))
    r = np.random.RandomState(2)
    for k in range(40):
        x = (r.rand() * W + 20 * math.sin(t + k)) % W; y = 250 + (r.rand() * (gy - 250) + t * 60 * (0.5 + r.rand())) % (gy - 250)
        d.ellipse([P(x - 4), P(y - 4), P(x + 4), P(y + 4)], fill=(255, 255, 255, 220))

def cap(d, x, y, s=1.0):
    # tapa metálica oxidada soldada sobre el pozo
    d.rectangle([P(x - 70 * s), P(y - 18 * s), P(x + 70 * s), P(y + 4 * s)], fill=(60, 40, 30, 255))
    d.ellipse([P(x - 95 * s), P(y - 46 * s), P(x + 95 * s), P(y + 6 * s)], fill=(150, 78, 36, 255), outline=(40, 24, 16, 255), width=I(4))
    d.ellipse([P(x - 70 * s), P(y - 38 * s), P(x + 70 * s), P(y - 6 * s)], fill=(178, 98, 50, 255))
    for k in range(8):
        a = k / 8 * 6.283
        d.ellipse([P(x + math.cos(a) * 80 * s - 5), P(y - 20 * s + math.sin(a) * 18 * s - 5), P(x + math.cos(a) * 80 * s + 5), P(y - 20 * s + math.sin(a) * 18 * s + 5)], fill=(90, 50, 30, 255))

def explorer(img, x, y, s, t, rot=0, arms=0.6, lamp=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    if lamp > 0: glow(d, x, y - 120 * s, 120 * s, (255, 240, 170), int(130 * lamp), 6)
    astronaut(img, x, y, s, rot=rot, arms=arms, legs=0.5 + 0.2 * math.sin(t * 3), suitc=SUIT, t=t)

def ftext(img, xy, s, size, col=WHITE, a=255, stroke=6):
    if a <= 3: return
    lay = layer(); text(ImageDraw.Draw(lay), xy, s, size, col, 255, stroke=stroke)
    if a < 255: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a / 255)))
    img.alpha_composite(lay)

def fossil(d, x, y, r, t, col=(255, 236, 190), a=255):
    # foraminífero en espiral (plancton fósil)
    pts = []
    for k in range(60):
        th = k / 60 * 4 * math.pi; rr = r * (0.15 + 0.85 * k / 60)
        pts.append((P(x + math.cos(th + t * 0.3) * rr), P(y + math.sin(th + t * 0.3) * rr)))
    d.line(pts, fill=col + (a,), width=I(5))
    for k in range(7):
        th = k / 7 * 6.283 + t * 0.3; rr = r * (0.3 + 0.1 * k)
        d.ellipse([P(x + math.cos(th) * rr - r * 0.12), P(y + math.sin(th) * rr - r * 0.12), P(x + math.cos(th) * rr + r * 0.12), P(y + math.sin(th) * rr + r * 0.12)], outline=col + (a,), width=I(3))

def diatom(d, x, y, r, rot, col=ICE, a=255):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], outline=col + (a,), width=I(5))
    d.ellipse([P(x - r * 0.55), P(y - r * 0.55), P(x + r * 0.55), P(y + r * 0.55)], outline=col + (a,), width=I(3))
    for k in range(16):
        an = k / 16 * 6.283 + rot
        d.line([P(x + math.cos(an) * r * 0.55), P(y + math.sin(an) * r * 0.55), P(x + math.cos(an) * r), P(y + math.sin(an) * r)], fill=col + (a,), width=I(3))

def drillbit(d, x, y, s, heat):
    c = tuple(int(STEEL[k] * (1 - heat) + (255, 120, 40)[k] * heat) for k in range(3))
    d.rectangle([P(x - 26 * s), P(y - 360 * s), P(x + 26 * s), P(y - 90 * s)], fill=(150, 156, 168, 255), outline=(30, 30, 40, 255), width=I(4))
    d.polygon([(P(x - 60 * s), P(y - 90 * s)), (P(x + 60 * s), P(y - 90 * s)), (P(x + 40 * s), P(y - 20 * s)), (P(x), P(y + 20 * s)), (P(x - 40 * s), P(y - 20 * s))], fill=c + (255,), outline=(30, 20, 20, 255))
    for k in range(-2, 3):
        d.polygon([(P(x + k * 22 * s - 8 * s), P(y - 30 * s)), (P(x + k * 22 * s + 8 * s), P(y - 30 * s)), (P(x + k * 18 * s), P(y + 6 * s))], fill=(255, 255, 255, 200))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        k = eo(clamp(t / 3.6))
        arctic_y = 600 - 300 * k
        arctic(img, t, gy=arctic_y)
        strata(img, t, 4000 * k, y0=arctic_y + 4, glowk=k)
        shaft(img, 540, arctic_y, 1360, 96, t, heat=k)
        cap(ImageDraw.Draw(img, "RGBA"), 540, arctic_y + 2, 1.0 * (1 - k))
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 1330, 160, LAVA, int(120 * k), 6)
        explorer(img, 540 + 10 * math.sin(t * 2), 700 + 420 * k, 0.42, t, rot=180 * k + 10 * math.sin(t * 3), arms=0.9)
        text(d, (540, 300), "SUPONGAMOS QUE…", 80, YEL, stroke=8)
        depth_meter(img, 12262 * k)
        if t > 0.8: pill(img, 330, 470, "RUSIA · ÁRTICO", 46, t, 0.8, face=ICE)
        stamp(img, "EL HOYO MÁS HONDO", 520, 1180, t, en(0) - 0.8, size=60, rot=-5)
    elif i == 1:
        arctic(img, t, gy=1000)
        d = ImageDraw.Draw(img, "RGBA")
        strata_lay = layer(); strata(strata_lay, t, 0, y0=1000); img.alpha_composite(strata_lay.crop((0, int(P(1000)), W * K, int(P(1360)))), (0, int(P(1000))))
        d = ImageDraw.Draw(img, "RGBA")
        cap(d, 300, 1000, 1.3)
        # comparación de ancho: círculo 23 cm vs hombros
        cx, cy = 690, 760
        kk = eo(clamp(u / 0.8))
        explorer(img, cx, cy - 30 + 8 * math.sin(t * 6) * clamp(u - 1.2), 1.25, t, arms=0.15)
        R = 115 * kk
        if R > 2:
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], outline=LIME + (255,), width=I(10))
        if u > 1.0:
            a = clamp((u - 1.0) / 0.3)
            d.line([P(cx - 120), P(cy), P(cx - 175), P(cy)], fill=LIME + (int(255 * a),), width=I(6))
            ftext(img, (cx - 275, cy), "23 cm", 72, LIME, a=255 * a, stroke=7)
        if u > 0.3: pill(img, 300, 420, "¿ANCHO?", 56, t, st(1) + 0.3, face=ICE)
        if u > 2.6: stamp(img, "¡NO CABES!", 400, 560, t, st(1) + 2.6, size=70, rot=6)
    elif i == 2:
        k = eo(clamp(u / 1.4))
        dep = 1500 + 4500 * k
        strata(img, t, dep)
        shaft(img, 260, 240, 1360, 70, t)
        d = ImageDraw.Draw(img, "RGBA")
        explorer(img, 260, 500 + 200 * k, 0.3, t, rot=170, arms=0.9)
        # ventana de lupa con fósiles
        a = clamp((u - 0.9) / 0.4)
        if a > 0:
            cx, cy, R = 620, 840, 260 * back(clamp((u - 0.9) / 0.45))
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=(30, 18, 14, 245), outline=SAND + (255,), width=I(10))
            if R > 120:
                fossil(dl, cx - 60, cy - 50, 90, t)
                diatom(dl, cx + 110, cy + 60, 62, t * 0.4)
                fossil(dl, cx + 70, cy - 140, 40, t + 1, col=SAND)
                diatom(dl, cx - 110, cy + 120, 38, -t * 0.5, col=LIME)
            dl.line([P(cx + R * 0.7), P(cy + R * 0.7), P(cx + R * 0.7 + 90), P(cy + R * 0.7 + 90)], fill=SAND + (255,), width=I(22))
            img.alpha_composite(lay)
        depth_meter(img, dep)
        if u > 1.8: pill(img, 600, 420, "PLANCTON FÓSIL", 54, t, st(2) + 1.8, face=SAND)
        counter(d, lambda v: f"{int(v):,} M AÑOS", 600, 1250, t, st(2) + 2.0, 1.2, 76, LIME, 2000)
    elif i == 3:
        # comparación: océano + Marianas vs pozo de Kola
        d = ImageDraw.Draw(img, "RGBA")
        sy, by = 360, 1320; sc = (by - sy) / 12262
        k = eo(clamp((u - 0.2) / 1.8))
        d.rectangle([0, P(240), P(W), P(sy)], fill=(120, 190, 230, 255))
        # océano
        ox0, ox1 = 90, 470
        ymar = sy + 10935 * sc
        d.rectangle([P(ox0), P(sy), P(ox1), P(by + 30)], fill=(60, 44, 36, 255))
        for j in range(40):
            f = j / 39; yy = sy + (ymar - sy) * f
            c = (int(30 - 25 * f), int(140 - 120 * f), int(200 - 150 * f))
            d.rectangle([P(ox0), P(yy), P(ox1), P(yy + (ymar - sy) / 39 + 2)], fill=c + (255,))
        d.line([P(ox0), P(sy), P(ox1), P(sy)], fill=(220, 250, 255, 255), width=I(6))
        text(d, (280, sy - 50), "OCÉANO", 46, ICE, stroke=5)
        text(d, (280, ymar - 50), "MARIANAS", 40, WHITE, stroke=5)
        text(d, (280, ymar + 40), "10,935 m", 50, ICE, stroke=6)
        d.line([P(ox0), P(ymar), P(ox1), P(ymar)], fill=ICE + (255,), width=I(5))
        # tierra con pozo
        gx0, gx1 = 600, 960
        for j in range(14):
            f = j / 13; yy = sy + (by - sy) * f
            d.rectangle([P(gx0), P(yy), P(gx1), P(yy + (by - sy) / 13 + 2)], fill=_rockcol(f) + (255,))
        d.rectangle([P(gx0 - 10), P(sy - 16), P(gx1 + 10), P(sy)], fill=(245, 250, 255, 255))
        text(d, (780, sy - 50), "KOLA", 46, LIME, stroke=5)
        ky = sy + 12262 * sc * k
        d.rectangle([P(770), P(sy), P(790), P(ky)], fill=(6, 4, 6, 255))
        glow(d, 780, ky, 30, LIME, 200, 5)
        d.ellipse([P(768), P(ky - 12), P(792), P(ky + 12)], fill=LIME + (255,))
        if k > 0.95: ftext(img, (780, by + 0), "12,262 m", 52, LIME, stroke=6)
        if u > 2.1:
            a = clamp((u - 2.1) / 0.3)
            d.line([P(520), P(ymar), P(520), P(by - 6)], fill=YEL + (int(255 * a),), width=I(6))
            d.line([P(470), P(ymar), P(770), P(ymar)], fill=YEL + (int(200 * a),), width=I(3))
            pill(img, 780, ymar - 90, "+1,327 m", 50, t, st(3) + 2.1, face=YEL)
    elif i == 4:
        k = clamp(u / (en(4) - st(4)))
        strata(img, t, 12262, glowk=0.6 + 0.4 * math.sin(t * 4) ** 2)
        d = ImageDraw.Draw(img, "RGBA")
        heat = eo(clamp(u / 2.2))
        shaft(img, 680, 240, 1250, 110, t, heat=heat)
        jit = 4 * math.sin(t * 40) * heat
        drillbit(d, 680 + jit, 1160, 1.0, heat)
        glow(d, 680, 1180, 200, LAVA, int(150 * heat), 7)
        for n in range(14):
            yy = 1200 - ((t * 120 + n * 70) % 600); xx = 680 + 120 * math.sin(n * 1.9 + t)
            d.ellipse([P(xx - 6), P(yy - 6), P(xx + 6), P(yy + 6)], fill=(255, 200, 120, int(200 * heat)))
        thermo(d, 180, 760, 0.25 + 0.7 * heat, "", RED)
        counter(d, lambda v: f"{int(v)} °C", 230, 520, t, st(4) + 0.1, 2.0, 92, LAVA, 180)
        if u > 1.0:
            a = clamp((u - 1.0) / 0.3)
            ftext(img, (220, 1200), "ESPERABAN 100 °C", 40, ICE, a=255 * a, stroke=5)
            d2 = ImageDraw.Draw(img, "RGBA")
        if u > 3.2: stamp(img, "¡SE RINDIERON!", 600, 330, t, st(4) + 3.2, size=70, rot=-5)
        depth_meter(img, 12262, col=LAVA)
    elif i == 5:
        # corte de la Tierra: 0.2 % del camino
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, R = 540, 1020, 560
        k = eo(clamp(u / 1.0))
        glow(d, cx, cy, R * 0.6, (255, 160, 60), 60, 6)
        lay = layer(); dl = ImageDraw.Draw(lay)
        for r, c in ((R, (70, 120, 200)), (R * 0.985, (150, 104, 66)), (R * 0.92, (200, 80, 36)), (R * 0.55, (250, 160, 40)), (R * 0.19, (255, 244, 170))):
            rr = r * (0.6 + 0.4 * k)
            dl.ellipse([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)], fill=c + (255,))
        lay = lay.crop((0, 0, W * K, int(P(1360))))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        topy = cy - R * (0.6 + 0.4 * k)
        # flecha al centro
        if u > 0.9:
            a = clamp((u - 0.9) / 0.4)
            d.line([P(cx), P(topy + 30), P(cx), P(cy - 20)], fill=WHITE + (int(160 * a),), width=I(4))
            ftext(img, (cx, cy + 0), "6,371 km", 54, INK if False else WHITE, a=255 * a, stroke=7)
        # lupa en la superficie
        if u > 1.4:
            b = back(clamp((u - 1.4) / 0.4))
            zx, zy, zr = 760, 640, 150 * b
            d.line([P(cx + 2), P(topy + 2), P(zx - zr * 0.7), P(zy + zr * 0.7)], fill=LIME + (255,), width=I(4))
            lay2 = layer(); d3 = ImageDraw.Draw(lay2)
            d3.ellipse([P(zx - zr), P(zy - zr), P(zx + zr), P(zy + zr)], fill=(150, 104, 66, 255), outline=LIME + (255,), width=I(8))
            d3.chord([P(zx - zr), P(zy - zr), P(zx + zr), P(zy + zr)], 180, 360, fill=(120, 190, 230, 255))
            if zr > 60:
                d3.rectangle([P(zx - 6), P(zy), P(zx + 6), P(zy + zr * 0.06)], fill=(10, 6, 8, 255))
                d3.ellipse([P(zx - 9), P(zy + zr * 0.06 - 9), P(zx + 9), P(zy + zr * 0.06 + 9)], fill=RED + (255,))
            img.alpha_composite(lay2)
        counter(d, lambda v: f"{v:.1f} %", 330, 520, t, st(5) + 1.8, 1.0, 120, LIME, 0.2)
        if u > 2.6: pill(img, 330, 640, "DEL CAMINO", 46, t, st(5) + 2.6, face=LIME)
        text(d, (540, 330), "CENTRO DE LA TIERRA", 56, YEL, a=255 * clamp(u / 0.4), stroke=7)
    elif i == 6:
        arctic(img, t, gy=1080)
        lay = layer(); strata(lay, t, 0, y0=1080); img.alpha_composite(lay.crop((0, int(P(1080)), W * K, int(P(1360)))), (0, int(P(1080))))
        d = ImageDraw.Draw(img, "RGBA")
        cap(d, 540, 1080, 1.5)
        pill(img, 540, 420, "¿CUÁNTOS AÑOS", 72, t, st(6) + 0.1, face=YEL)
        pill(img, 540, 545, "TARDARON?", 72, t, st(6) + 0.25, face=YEL)
        for k, (lbl, col) in enumerate((("5", ICE), ("10", LIME), ("20+", LAVA))):
            a = clamp((u - 0.8 - k * 0.25) / 0.3)
            if a > 0:
                x = 270 + k * 270
                d2 = ImageDraw.Draw(img, "RGBA")
                d2.ellipse([P(x - 80), P(700), P(x + 80), P(860)], fill=(14, 10, 20, int(220 * a)), outline=col + (int(255 * a),), width=I(7))
                ftext(img, (x, 780), lbl, 70, col, a=255 * a, stroke=6)
        ftext(img, (540, 930), "DIME EL NÚMERO 👇" if False else "DIME EL NÚMERO", 50, WHITE, a=255 * clamp((u - 1.6) / 0.3), stroke=6)
        if t > en(6) - 1.5: pill(img, 540, 1010, "SÍGUEME · PARTE 2", 64, t, en(6) - 1.5, face=LIME)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.6, st(3) + 2.1, st(4) + 3.2]
