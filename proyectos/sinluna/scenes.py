# SIN LUNA — "¿Qué pasaría si…?" (se ejecuta dentro de engine/viral.py)
# Paleta: medianoche ciruela / malva oscuro, Luna plateada, coral y arena cálida, mar turquesa
# (distinta de la noche polar azul petróleo con aurora verde de oymiakon)
SILV = (225, 228, 245); CORAL = (255, 118, 108); SAND = (238, 200, 150); SEA = (30, 130, 150)
SEA2 = (14, 70, 96); PLUM = (120, 60, 150); MINT = (110, 240, 200); GOLDC = (255, 200, 80)

_T = [0.0]
_BG = {}
def plum_bg(img, dark=0.0):
    key = round(dark, 2)
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([10, 4, 22.0]); mid = np.array([58, 20, 72.0]); low = np.array([110, 46, 90.0])
        f = np.clip(y * 1.3, 0, 1)
        arr = top * (1 - f)[..., None] + mid * f[..., None]
        g = np.exp(-((y - 0.62) * 6) ** 2)[..., None]
        arr = arr + g * low * 0.6
        neb = np.exp(-(((x + 0.4) ** 2) * 3 + ((y - 0.25) * 5) ** 2))[..., None] * np.array([90, 30, 90.0])
        arr = arr + neb * 0.5
        r = np.random.RandomState(21); stl = np.zeros((h, w))
        for k in range(300):
            sx, sy = int(r.rand() * w), int(r.rand() * h * 0.7); stl[sy, sx] = 0.3 + 0.7 * r.rand()
        arr = arr + stl[..., None] * np.array([255, 235, 245.0])
        arr = arr * (1 - 0.7 * dark)
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

def sea(img, y0, t, refl=1.0, amp=8, dark=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    c1 = tuple(int(c * (1 - 0.6 * dark)) for c in SEA2)
    dl.rectangle([0, P(y0), P(W), P(1380)], fill=c1 + (255,))
    for k in range(10):
        yy = y0 + 20 + k * 40 + amp * math.sin(t * 1.6 + k)
        dl.line([P(0), P(yy), P(W), P(yy + 6 * math.sin(k))], fill=SEA + (int(90 * (1 - dark)),), width=I(4))
    img.alpha_composite(lay)
    if refl > 0.02:
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(9):
            yy = y0 + 25 + k * 42
            hw = (40 + k * 22) * (1 + 0.15 * math.sin(t * 3 + k))
            d.rounded_rectangle([P(540 - hw), P(yy - 5), P(540 + hw), P(yy + 5)], P(5), fill=SILV + (int(200 * refl * (1 - k / 11)),))

def the_moon(img, x, y, R, t, k=1.0):
    """k=1 visible, k=0 desaparecida"""
    if k <= 0.01: return
    lay = layer()
    put_sphere(lay, x, y, R, t * 0.05, "moon", light=(-0.2, -0.2, 0.95), atmo=(200, 200, 255))
    place(img, lay, x, y, 1.0 + 0.25 * (1 - k), 0, k)

def crab(d, x, y, s, t, k=0.0):
    col = tuple(int(CORAL[j] * (1 - k) + 110 * k) for j in range(3))
    for sx in (-1, 1):
        for j in range(3):
            d.line([P(x + sx * 40 * s), P(y + (j * 12 - 5) * s), P(x + sx * (80 + 6 * j) * s), P(y + (30 + j * 10 + 5 * math.sin(t * 8 + j)) * s)], fill=col + (255,), width=I(8 * s))
        d.line([P(x + sx * 40 * s), P(y - 15 * s), P(x + sx * 70 * s), P(y - 60 * s)], fill=col + (255,), width=I(10 * s))
        d.ellipse([P(x + sx * 70 * s - 22 * s), P(y - 85 * s), P(x + sx * 70 * s + 22 * s), P(y - 45 * s)], fill=col + (255,))
    d.ellipse([P(x - 60 * s), P(y - 35 * s), P(x + 60 * s), P(y + 30 * s)], fill=col + (255,))
    for sx in (-1, 1):
        d.line([P(x + sx * 16 * s), P(y - 30 * s), P(x + sx * 20 * s), P(y - 55 * s)], fill=col + (255,), width=I(5 * s))
        d.ellipse([P(x + sx * 20 * s - 9 * s), P(y - 64 * s), P(x + sx * 20 * s + 9 * s), P(y - 46 * s)], fill=WHITE + (255,))
        d.ellipse([P(x + sx * 20 * s - 4 * s), P(y - 59 * s), P(x + sx * 20 * s + 4 * s), P(y - 51 * s)], fill=INK + (255,))

def starfish(d, x, y, s, rot, k=0.0):
    col = tuple(int(GOLDC[j] * (1 - k) + 110 * k) for j in range(3))
    pts = []
    for j in range(10):
        a = rot + j * math.pi / 5 - math.pi / 2
        r = (70 if j % 2 == 0 else 28) * s
        pts.append((P(x + math.cos(a) * r), P(y + math.sin(a) * r)))
    d.polygon(pts, fill=col + (255,))
    for j in range(5):
        a = rot + j * 2 * math.pi / 5 - math.pi / 2
        d.ellipse([P(x + math.cos(a) * 35 * s - 5 * s), P(y + math.sin(a) * 35 * s - 5 * s), P(x + math.cos(a) * 35 * s + 5 * s), P(y + math.sin(a) * 35 * s + 5 * s)], fill=(255, 240, 200, 255))

def mussel(d, x, y, s, rot, k=0.0):
    col = tuple(int(c * (1 - k) + 100 * k) for c in (60, 50, 110))
    lay_pts = []
    for j in range(20):
        a = j / 20 * 6.283
        rx, ry = 26 * s, 60 * s
        px, py = math.cos(a) * rx, math.sin(a) * ry
        ca, sa = math.cos(rot), math.sin(rot)
        lay_pts.append((P(x + px * ca - py * sa), P(y + px * sa + py * ca)))
    d.polygon(lay_pts, fill=col + (255,), outline=(170, 150, 230, 255))

def turtle(d, x, y, s, ang, t, k=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (P(x + px * ca - py * sa), P(y + px * sa + py * ca))
    fl = 10 * math.sin(t * 10 + x)
    for (px, py, ex, ey) in ((18, -18, 34, -34 - fl * 0.6), (18, 18, 34, 34 + fl * 0.6), (-18, -16, -32, -26 + fl * 0.4), (-18, 16, -32, 26 - fl * 0.4)):
        d.line([R(px, py), R(ex, ey)], fill=(110, 170, 110, 255), width=I(10 * s / 1.0))
    hx, hy = x + 38 * ca * s, y + 38 * sa * s
    d.ellipse([P(hx - 11 * s), P(hy - 11 * s), P(hx + 11 * s), P(hy + 11 * s)], fill=(130, 190, 120, 255))
    d.ellipse([P(x - 30 * s), P(y - 30 * s), P(x + 30 * s), P(y + 30 * s)], fill=(70, 110, 70, 255), outline=(150, 200, 120, 255), width=I(4))
    d.ellipse([P(x - 14 * s), P(y - 14 * s), P(x + 14 * s), P(y + 14 * s)], fill=(100, 140, 80, 255))

def beach(img, y0, t, dark=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    sc = tuple(int(c * (1 - 0.65 * dark)) for c in SAND)
    pts = [(P(x), P(y0 + 20 * math.sin(x / 140))) for x in range(0, W + 20, 20)]
    dl.polygon(pts + [(P(W), P(1380)), (0, P(1380))], fill=sc + (255,))
    r = np.random.RandomState(5)
    for k in range(70):
        sx, sy = r.rand() * W, y0 + 40 + r.rand() * (1380 - y0 - 40)
        dl.ellipse([P(sx - 3), P(sy - 3), P(sx + 3), P(sy + 3)], fill=tuple(int(c * 0.8) for c in sc) + (255,))
    img.alpha_composite(lay)

def card(img, x, y, w, h, title, col, t, t0, icon):
    a = back((t - t0) / 0.4)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2 + 12), P(x + w / 2), P(y + h / 2 + 12)], P(40), fill=(0, 0, 0, 140))
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)], P(40), fill=(30, 14, 44, 255), outline=col + (255,), width=I(7))
    icon(lay, d)
    text(d, (x, y + h / 2 - 70), title, 58, col, stroke=6)
    place(img, lay, x, y, a)

def SCENE(i, img, t, q):
    _T[0] = t
    u = t - st(i)
    if i == 0:
        plum_bg(img, 0.0)
        k = 1.0
        t_gone = en(0) - 0.9
        if t > t_gone: k = max(0.0, 1 - (t - t_gone) / 0.45)
        fl = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7)
        sea(img, 1050, t, refl=k * fl)
        d = ImageDraw.Draw(img, "RGBA")
        if k > 0.02: glow(d, 540, 760, 300, (200, 190, 255), int(150 * k), 9)
        the_moon(img, 540, 760, 290, t, k * fl if t > t_gone else fl)
        d = ImageDraw.Draw(img, "RGBA")
        if t > t_gone:
            for j in range(16):
                a = j / 16 * 6.283
                rr = 290 + (t - t_gone) * 700
                glow(d, 540 + math.cos(a) * rr, 760 + math.sin(a) * rr, 14, SILV, int(200 * max(0, 1 - (t - t_gone) * 1.6)))
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, SILV, stroke=8)
        pill(img, 540, 420, "LA LUNA DESAPARECIERA", 58, t, 0.0, face=CORAL, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡DESAPARECIÓ!", 540, 1220, t, en(0) - 0.8, size=82, rot=-5, face=PLUM)
    elif i == 1:
        dk = eo(clamp((u - 0.3) / 1.8))
        plum_bg(img, 0.85 * dk)
        sea(img, 1150, t, refl=0.0, dark=dk)
        d = ImageDraw.Draw(img, "RGBA")
        # eclipse: el Sol con la silueta de la Luna que se borra
        sx, sy, R = 540, 760, 200
        glow(d, sx, sy, R, (255, 190, 80), 170, 9)
        d.ellipse([P(sx - R), P(sy - R), P(sx + R), P(sy + R)], fill=(255, 214, 110, 255))
        mx = sx - 420 + 420 * eo(clamp((u - 0.1) / 1.6))
        ma = 1.0 - clamp((u - 2.3) / 0.6)
        if ma > 0.01:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.ellipse([P(mx - R * 1.02), P(sy - R * 1.02), P(mx + R * 1.02), P(sy + R * 1.02)], fill=(12, 6, 20, 255))
            place(img, lay, 540, 760, 1.0, 0, ma)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 2.3:
            d.line([P(sx - 260), P(sy - 260), P(sx + 260), P(sy + 260)], fill=CORAL + (255,), width=I(22))
            d.line([P(sx + 260), P(sy - 260), P(sx - 260), P(sy + 260)], fill=CORAL + (255,), width=I(22))
        pill(img, 540, 1080, "NOCHES MUCHO MÁS OSCURAS", 48, t, st(1) + 0.5, face=SILV, fg=INK)
        if u > 2.7: stamp(img, "0 ECLIPSES TOTALES", 540, 1250, t, st(1) + 2.7, size=60, rot=4, face=CORAL)
    elif i == 2:
        plum_bg(img, 0.6)
        d = ImageDraw.Draw(img, "RGBA")
        # corte de playa: rampa de arena y nivel del mar que sube y baja
        shrink = eo(clamp((u - 1.0) / 1.8))
        amp = 170 * (1 - 0.6 * shrink)
        lvl = 900 - amp * math.sin(t * 2.4)
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rectangle([0, P(lvl), P(W), P(1360)], fill=SEA2 + (255,))
        for k in range(6):
            yy = lvl + 10 + k * 60
            dl.line([P(0), P(yy), P(W), P(yy + 8 * math.sin(t * 2 + k))], fill=SEA + (120,), width=I(5))
        dl.polygon([(P(380), P(1360)), (P(W), P(560)), (P(W), P(1360))], fill=SAND + (255,))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        # marcas de pleamar de hoy vs sin luna
        d.line([P(80), P(900 - 170), P(700), P(900 - 170)], fill=WHITE + (180,), width=I(4))
        text(d, (200, 900 - 205), "HOY", 40, WHITE, stroke=5)
        if u > 1.0:
            hy = 900 - 170 * 0.4
            d.line([P(80), P(hy), P(700), P(hy)], fill=CORAL + (255,), width=I(6))
            text(d, (250, hy - 35), "SIN LUNA", 40, CORAL, stroke=5)
        # el Sol pequeño, ahora único motor
        if u > 1.6:
            glow(d, 930, 340, 50, (255, 190, 80), 150, 7)
            d.ellipse([P(880), P(290), P(980), P(390)], fill=(255, 214, 110, 255))
            pill(img, 450, 340, "SOLO EL SOL LAS MUEVE", 46, t, st(2) + 1.6, face=GOLDC, fg=INK)
        if u > 2.8: stamp(img, "¡MENOS DE LA MITAD!", 540, 1240, t, st(2) + 2.8, size=58, rot=-4, face=PLUM)
    elif i == 3:
        plum_bg(img, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        # charco de marea visto de cerca
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rounded_rectangle([P(60), P(560), P(1020), P(1340)], P(80), fill=(60, 44, 70, 255))
        dl.rounded_rectangle([P(90), P(590), P(990), P(1310)], P(70), fill=(18, 90, 110, 255))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        gk = eo(clamp((u - 2.2) / 1.6))
        # alimento que entra con la marea y se detiene
        r = np.random.RandomState(4)
        fa = 1 - clamp((u - 1.2) / 1.0)
        for k in range(40):
            fx = 100 + (r.rand() * 900 + t * 160 * (0.5 + r.rand())) % 880
            fy = 620 + r.rand() * 660
            d.ellipse([P(fx - 6), P(fy - 6), P(fx + 6), P(fy + 6)], fill=MINT + (int(220 * fa),))
        crab(d, 330, 1020 + 6 * math.sin(t * 3), 1.15, t if gk < 0.5 else 0, gk)
        starfish(d, 770, 860, 1.3, 0.2 + 0.1 * math.sin(t), gk)
        for j, (mx, my, rr) in enumerate(((680, 1160, 0.5), (780, 1180, -0.3), (880, 1140, 0.2), (220, 750, 0.6), (300, 720, -0.2))):
            mussel(d, mx, my, 0.9, rr, gk)
        pill(img, 540, 380, "LA MAREA TRAE SU COMIDA", 46, t, st(3) + 0.3, face=MINT, fg=INK)
        if u > 3.0: stamp(img, "¡SIN COMIDA!", 540, 1250, t, st(3) + 3.0, size=66, rot=5, face=CORAL)
    elif i == 4:
        gone = u > 1.9
        plum_bg(img, 0.2 if not gone else 0.85)
        d = ImageDraw.Draw(img, "RGBA")
        if not gone:
            glow(d, 820, 360, 80, (210, 200, 255), 140, 8)
        sea(img, 640, t, refl=0.0 if gone else 0.6, dark=0.7 if gone else 0.1)
        beach(img, 760, t, dark=0.75 if gone else 0.2)
        if not gone:
            the_moon(img, 820, 360, 75, t)
        d = ImageDraw.Draw(img, "RGBA")
        r = np.random.RandomState(9)
        for k in range(9):
            bx, by = 140 + r.rand() * 800, 1080 + r.rand() * 240
            if not gone:
                ang = -math.pi / 2 + 0.25 * (r.rand() - 0.5)
                prog = u * 60
            else:
                ang = r.rand() * 6.283 + 0.6 * math.sin(t * 1.5 + k)
                prog = 1.9 * 60
            x = bx + math.cos(ang) * (prog if not gone else 0) + (0 if not gone else 40 * math.sin(t * 1.2 + k * 2))
            y = by + math.sin(ang) * (prog if not gone else 0) - (0 if not gone else 0) + (0 if not gone else 30 * math.cos(t * 1.1 + k))
            if not gone: x, y = bx, by - prog
            turtle(d, x, y, 1.5, ang if not gone else ang, t)
        if not gone:
            for k in range(3):
                ax = 300 + k * 240
                d.line([P(ax), P(1040), P(ax), P(880)], fill=SILV + (200,), width=I(8))
                d.polygon([(P(ax - 22), P(890)), (P(ax + 22), P(890)), (P(ax), P(850))], fill=SILV + (220,))
            pill(img, 540, 1360 - 50, "SIGUEN LA LUZ DE LA LUNA", 44, t, st(4) + 0.3, face=SILV, fg=INK)
        else:
            for k in range(4):
                qx = 220 + k * 220
                text(d, (qx, 980 + 20 * math.sin(t * 3 + k)), "?", 90, CORAL, stroke=7)
            stamp(img, "¡PERDIDAS!", 540, 520, t, st(4) + 1.9, size=72, rot=-5, face=CORAL)
    elif i == 5:
        plum_bg(img, 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, R = 540, 820, 300
        wob = 23.5 + (6 + 22 * eo(clamp((u - 1.6) / 3.5))) * math.sin(t * 2.2) * clamp((u - 1.2) / 0.6)
        put_sphere(img, cx, cy, R, t * 0.3, "earth", atmo=(120, 200, 255))
        d = ImageDraw.Draw(img, "RGBA")
        a = math.radians(wob)
        ex, ey = math.sin(a) * (R + 140), -math.cos(a) * (R + 140)
        d.line([P(cx - ex), P(cy - ey), P(cx + ex), P(cy + ey)], fill=CORAL + (255,), width=I(10))
        d.ellipse([P(cx + ex - 16), P(cy + ey - 16), P(cx + ex + 16), P(cy + ey + 16)], fill=CORAL + (255,))
        d.line([P(cx), P(cy - R - 160), P(cx), P(cy + R + 160)], fill=WHITE + (120,), width=I(4))
        if u < 1.2:
            counter(d, lambda v: f"{v:.1f}°", 540, 1250, t, st(5) + 0.2, 0.9, 120, SILV, 23.5)
        else:
            text(d, (540, 1250), f"{abs(wob):.0f}°", 120, CORAL if abs(wob - 23.5) > 8 else SILV, stroke=9)
        if u > 0.3: pill(img, 540, 320, "INCLINACIÓN DE LA TIERRA", 46, t, st(5) + 0.3, face=SILV, fg=INK)
        if u > 3.0: stamp(img, "¡SE TAMBALEA!", 540, 440, t, st(5) + 3.0, size=66, rot=4, face=CORAL)
        if u > 4.6: pill(img, 540, 1110, "LUGARES SIN SOL POR MESES", 46, t, st(5) + 4.6, face=PLUM, fg=WHITE)
    elif i == 6:
        plum_bg(img, 0.15)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿QUÉ EXTRAÑARÍAS", 80, WHITE, stroke=9)
        text(d, (540, 425), "MÁS?", 92, CORAL, stroke=9)
        def ic_tide(lay, dd):
            for k in range(3):
                yy = 760 + k * 50
                pts = [(P(x), P(yy + 22 * math.sin(x / 40 + t * 3 + k))) for x in range(110, 471, 10)]
                dd.line(pts, fill=MINT + (255,), width=I(12))
        def ic_moon(lay, dd):
            put_sphere(lay, 790, 790, 105, t * 0.05, "moon", light=(-0.2, -0.2, 0.95), atmo=(200, 200, 255))
        card(img, 290, 830, 420, 520, "MAREAS", MINT, t, st(6) + 0.2, ic_tide)
        card(img, 790, 830, 420, 520, "LUNA LLENA", SILV, t, st(6) + 0.5, ic_moon)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 830), "O", 70, GOLDC, stroke=8)
        if t < en(6) - 1.5: pill(img, 540, 1230, "DIME CUÁL", 66, t, st(6) + 0.9, face=CORAL, fg=INK)
        else: pill(img, 540, 1230, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=PLUM, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.7, st(2) + 2.8, st(3) + 3.0, st(4) + 1.9, st(5) + 3.0]
