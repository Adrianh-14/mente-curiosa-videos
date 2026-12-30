# SIN MOSQUITOS — "¿Qué pasaría si…?" desaparecieran todos los mosquitos (se ejecuta dentro de engine/viral.py)
# Paleta: pantano nocturno verde botella/esmeralda con acentos lima, magenta y crema
# (distinta del atardecer ámbar/petróleo de singiro)
LIME = (170, 240, 80); MAG = (240, 70, 160); CREAM = (250, 246, 225); EMER = (40, 200, 140)
BLOOD = (220, 40, 60); ICE = (200, 235, 255); MUD = (40, 34, 26); GREY = (110, 120, 115)

_BG = {}
def swamp_bg(img, tint=0.0, cold=0.0):
    key = (round(tint, 2), round(cold, 2))
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([4, 16, 14.0]); mid = np.array([14, 64, 48.0]); low = np.array([6, 26, 20.0])
        f1 = np.clip(y / 0.5, 0, 1); f2 = np.clip((y - 0.5) / 0.5, 0, 1)
        arr = top * (1 - f1)[..., None] + mid * f1[..., None]
        arr = arr * (1 - f2)[..., None] + low * f2[..., None]
        moonb = np.exp(-(((x - 0.45) * 2.2) ** 2 + ((y - 0.28) * 5) ** 2))[..., None] * np.array([60, 90, 60.0])
        arr = arr + moonb
        if cold > 0:
            ic = np.array([60, 90, 120.0]) * (1 - y * 0.6)[..., None] + np.array([150, 190, 215.0]) * (y * 0.6)[..., None]
            arr = arr * (1 - cold) + ic * cold
        arr = arr * (1 - 0.5 * tint)
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

RB = np.random.RandomState(21)
BOKEH = [(RB.rand() * W, 250 + RB.rand() * 1100, 4 + 10 * RB.rand(), RB.rand() * 6.28) for _ in range(26)]
def fireflies(img, t, a=1.0, col=LIME):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, ph in BOKEH:
        xx = x + 30 * math.sin(t * 0.4 + ph); yy = y + 20 * math.cos(t * 0.5 + ph)
        aa = int(a * (90 + 80 * math.sin(t * 2 + ph)))
        if aa > 10: glow(d, xx, yy, r, col, aa, 5)

def reeds(d, t, base=1360, col=(10, 40, 28)):
    r = np.random.RandomState(4)
    for k in range(34):
        x = r.rand() * W; h = 160 + r.rand() * 260; sw = 18 * math.sin(t * 1.3 + k)
        d.line([P(x), P(base), P(x + sw), P(base - h)], fill=col + (255,), width=I(6 + r.rand() * 6))
        if r.rand() < 0.35:
            d.ellipse([P(x + sw - 9), P(base - h - 40), P(x + sw + 9), P(base - h + 10)], fill=(60, 40, 24, 255))

def mosq(img, x, y, s, t, rot=0, col=(40, 36, 34), alpha=1.0, wing=(210, 235, 255)):
    """mosquito de perfil mirando a la izquierda"""
    if alpha <= 0.01 or s <= 0.01: return
    X0, Y0 = x, y
    half = 230 * s + 4
    lay = Image.new("RGBA", (I(2 * half), I(2 * half)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    x, y = half, half
    flap = math.sin(t * 60 + X0 * 0.1)
    # alas (translúcidas)
    for k, off in enumerate((-1, 1)):
        wy = -70 * s - 30 * s * flap * off
        d.ellipse([P(x - 10 * s), P(y + wy - 30 * s), P(x + 150 * s), P(y + wy + 30 * s)], fill=wing + (110,), outline=wing + (200,), width=I(max(1, 3 * s)))
    # patas
    for k in range(3):
        bx = x - 20 * s + k * 26 * s
        kx = bx - 50 * s + k * 40 * s; ky = y + 40 * s
        d.line([P(bx), P(y + 10 * s), P(kx), P(ky - 30 * s * (1 - k * 0.3)), P(kx - 40 * s + k * 50 * s), P(y + 140 * s)], fill=col + (255,), width=I(max(1, 5 * s)))
    # abdomen rayado
    d.ellipse([P(x + 10 * s), P(y - 22 * s), P(x + 210 * s), P(y + 22 * s)], fill=col + (255,))
    for k in range(5):
        sx = x + 50 * s + k * 30 * s
        d.line([P(sx), P(y - 18 * s), P(sx), P(y + 18 * s)], fill=(230, 230, 230, 200), width=I(max(1, 5 * s)))
    # tórax y cabeza
    d.ellipse([P(x - 45 * s), P(y - 35 * s), P(x + 30 * s), P(y + 30 * s)], fill=col + (255,))
    d.ellipse([P(x - 80 * s), P(y - 22 * s), P(x - 40 * s), P(y + 18 * s)], fill=col + (255,))
    d.ellipse([P(x - 74 * s), P(y - 16 * s), P(x - 56 * s), P(y + 2 * s)], fill=MAG + (255,))
    # probóscide
    d.line([P(x - 76 * s), P(y + 4 * s), P(x - 170 * s), P(y + 40 * s)], fill=col + (255,), width=I(max(1, 5 * s)))
    d.line([P(x - 70 * s), P(y - 14 * s), P(x - 120 * s), P(y - 46 * s)], fill=col + (255,), width=I(max(1, 3 * s)))
    if rot: lay = lay.rotate(rot, resample=Image.BILINEAR)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    px, py = I(X0 - half), I(Y0 - half)
    sx0, sy0 = max(0, -px), max(0, -py)
    ex, ey = min(lay.size[0], img.size[0] - px), min(lay.size[1], img.size[1] - py)
    if ex > sx0 and ey > sy0:
        img.alpha_composite(lay.crop((sx0, sy0, ex, ey)), (px + sx0, py + sy0))

def cockroach(d, x, y, s, col=(120, 60, 30)):
    for k in range(3):
        for sg in (-1, 1):
            bx = x - 40 * s + k * 40 * s
            d.line([P(bx), P(y), P(bx + sg * 30 * s - 20 * s), P(y + sg * 70 * s), P(bx + sg * 10 * s - 50 * s), P(y + sg * 110 * s)], fill=(60, 30, 14, 255), width=I(6 * s))
    d.ellipse([P(x - 130 * s), P(y - 60 * s), P(x + 110 * s), P(y + 60 * s)], fill=col + (255,))
    d.line([P(x - 10 * s), P(y - 58 * s), P(x - 10 * s), P(y + 58 * s)], fill=(70, 34, 14, 255), width=I(4 * s))
    d.ellipse([P(x + 80 * s), P(y - 40 * s), P(x + 150 * s), P(y + 40 * s)], fill=(90, 44, 20, 255))
    for sg in (-1, 1):
        d.line([P(x + 140 * s), P(y + sg * 20 * s), P(x + 230 * s), P(y + sg * 110 * s), P(x + 280 * s), P(y + sg * 120 * s)], fill=(70, 34, 14, 255), width=I(4 * s))

def caribou(d, x, y, s, col=(120, 90, 64)):
    # patas
    for lx in (-120, -80, 90, 130):
        d.rounded_rectangle([P(x + lx * s - 12 * s), P(y + 40 * s), P(x + lx * s + 12 * s), P(y + 230 * s)], P(10 * s), fill=tuple(int(c * 0.8) for c in col) + (255,))
    d.ellipse([P(x - 180 * s), P(y - 70 * s), P(x + 180 * s), P(y + 90 * s)], fill=col + (255,))
    d.ellipse([P(x - 60 * s), P(y + 0 * s), P(x + 120 * s), P(y + 85 * s)], fill=(225, 215, 195, 255))  # panza clara
    # cuello y cabeza
    d.polygon([(P(x + 120 * s), P(y - 40 * s)), (P(x + 200 * s), P(y - 170 * s)), (P(x + 250 * s), P(y - 150 * s)), (P(x + 180 * s), P(y + 20 * s))], fill=col + (255,))
    d.ellipse([P(x + 190 * s), P(y - 200 * s), P(x + 300 * s), P(y - 130 * s)], fill=col + (255,))
    d.ellipse([P(x + 238 * s), P(y - 186 * s), P(x + 254 * s), P(y - 170 * s)], fill=INK + (255,))
    # astas
    ac = (235, 225, 200, 255)
    for sg, ox in ((1, 0), (-1, -20)):
        bx, by = x + 220 * s + ox * s, y - 195 * s
        d.line([P(bx), P(by), P(bx - 40 * s), P(by - 120 * s), P(bx - 10 * s), P(by - 220 * s)], fill=ac, width=I(10 * s))
        d.line([P(bx - 30 * s), P(by - 90 * s), P(bx + 40 * s), P(by - 150 * s)], fill=ac, width=I(8 * s))
        d.line([P(bx - 20 * s), P(by - 170 * s), P(bx - 90 * s), P(by - 220 * s)], fill=ac, width=I(8 * s))

def bird(d, x, y, s, col, a=255, flap=0.0):
    d.ellipse([P(x - 40 * s), P(y - 22 * s), P(x + 40 * s), P(y + 26 * s)], fill=col + (a,))
    d.ellipse([P(x + 20 * s), P(y - 44 * s), P(x + 56 * s), P(y - 8 * s)], fill=col + (a,))
    d.polygon([(P(x + 54 * s), P(y - 30 * s)), (P(x + 80 * s), P(y - 24 * s)), (P(x + 54 * s), P(y - 18 * s))], fill=(255, 190, 60, a))
    d.ellipse([P(x + 38 * s), P(y - 34 * s), P(x + 46 * s), P(y - 26 * s)], fill=INK + (a,))
    wy = -30 * s * flap
    d.polygon([(P(x - 20 * s), P(y - 6 * s)), (P(x + 14 * s), P(y - 6 * s)), (P(x - 30 * s), P(y - 50 * s + wy))], fill=tuple(int(c * 0.75) for c in col) + (a,))
    d.polygon([(P(x - 38 * s), P(y)), (P(x - 70 * s), P(y - 14 * s)), (P(x - 70 * s), P(y + 16 * s))], fill=col + (a,))

def drop(d, x, y, r, col=BLOOD, a=255):
    d.ellipse([P(x - r), P(y - r * 0.2), P(x + r), P(y + r * 1.8)], fill=col + (a,))
    d.polygon([(P(x - r * 0.93), P(y + r * 0.4)), (P(x + r * 0.93), P(y + r * 0.4)), (P(x), P(y - r * 1.6))], fill=col + (a,))

def vcard(img, x, y, w, h, title, col, face, t, t0, icon):
    a = back((t - t0) / 0.4)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2 + 12), P(x + w / 2), P(y + h / 2 + 12)], P(40), fill=(0, 0, 0, 140))
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)], P(40), fill=face + (255,), outline=col + (255,), width=I(7))
    icon(lay, d)
    text(d, (x, y + h / 2 - 70), title, 50, col, stroke=6)
    place(img, lay, x, y, a)

SW = np.random.RandomState(7)
SWARM = [(SW.rand() * 6.28, 120 + SW.rand() * 330, 0.6 + SW.rand() * 1.2, 0.18 + 0.14 * SW.rand(), SW.rand()) for _ in range(22)]
def swarm(img, t, cx, cy, spread=1.0, alpha=1.0, pop=None, sc=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for k, (ph, rad, sp, s, z) in enumerate(SWARM):
        ang = ph + t * sp
        x = cx + math.cos(ang) * rad * spread; y = cy + math.sin(ang * 1.3) * rad * 0.8 * spread
        a = alpha
        if pop is not None:
            tp = pop + z * 0.35
            if t > tp:
                f = clamp((t - tp) / 0.18)
                if f < 1: glow(d, x, y, 40 * f + 10, CREAM, int(200 * (1 - f)), 4)
                continue
        mosq(img, x, y, s * sc, t, rot=10 * math.sin(t * 3 + ph), alpha=a)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        swamp_bg(img)
        fireflies(img, t, 0.7)
        d = ImageDraw.Draw(img, "RGBA"); reeds(d, t)
        tb = en(0) - 0.9
        swarm(img, t, 540, 820, 1.0, pop=tb)
        if t < tb:
            mosq(img, 560 + 20 * math.sin(t * 2), 820 + 16 * math.cos(t * 3), 1.6 + 0.15 * min(1, t), t, rot=-6)
        else:
            f = clamp((t - tb) / 0.25)
            d = ImageDraw.Draw(img, "RGBA")
            glow(d, 560, 820, 120 + 300 * f, CREAM, int(230 * (1 - f)), 6)
            if f < 1: mosq(img, 560, 820, 1.75 * (1 - f), t, rot=-6, alpha=1 - f)
            if t > tb + 0.2:
                d = ImageDraw.Draw(img, "RGBA")
                counter(d, lambda v: f"{int(v):,}", 540, 760, t, tb + 0.2, 0.5, 150, CREAM, 0)
                text(d, (540, 880), "MOSQUITOS", 70, LIME, stroke=8)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, CREAM, stroke=8)
        pill(img, 540, 420, "DESAPARECIERAN LOS MOSQUITOS", 50, t, 0.0, face=LIME, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡TODOS, DE GOLPE!", 540, 1240, t, en(0) - 0.8, size=76, rot=-5, face=MAG)
    elif i == 1:
        swamp_bg(img, 0.3)
        fireflies(img, t, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        cols, rows = 5, 7; x0, y0, dx, dy = 180, 520, 180, 110
        n = int(clamp((u - 0.2) / 1.6) * 35 + 0.999)
        red = u > 2.6
        for k in range(min(35, n)):
            cx, cy = x0 + (k % cols) * dx, y0 + (k // cols) * dy
            hot = red and k in (17, 12)
            colm = (225, 230, 215) if not red else ((30, 26, 26) if hot else (70, 80, 76))
            if hot: glow(d, cx, cy, 60, MAG, 200, 6)
            mosq(img, cx + 24, cy, 0.4, t, col=colm, alpha=1.0 if (hot or not red) else 0.45,
                 wing=(255, 200, 230) if hot else (190, 215, 235))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} ESPECIES", 540, 340, t, st(1) + 0.2, 1.6, 92, LIME, 3500)
        text(d, (540, 1300), "CADA ICONO = 100 ESPECIES", 34, CREAM, stroke=5)
        if red: stamp(img, "SOLO ~200 TE PICAN", 540, 450, t, st(1) + 2.6, size=64, rot=4, face=MAG)
    elif i == 2:
        swamp_bg(img, 0.15)
        d = ImageDraw.Draw(img, "RGBA")
        # escudo verde con check que "corta" el contagio
        cx, cy = 540, 780
        glow(d, cx, cy, 230, EMER, 120, 7)
        mosq(img, cx + 40, cy, 1.25, t, rot=-4)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 1.0) / 0.4))
        if k > 0:
            R = 300
            d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], outline=MAG + (255,), width=I(30))
            ang = math.radians(-45)
            d.line([P(cx - R * 0.7 * k), P(cy - R * 0.7 * k), P(cx + R * 0.7 * k), P(cy + R * 0.7 * k)], fill=MAG + (255,), width=I(30))
        pill(img, 540, 330, "MALARIA", 66, t, st(2) + 0.2, face=CREAM, fg=INK)
        if u > 1.4: text(d, (540, 450), "DEJA DE CONTAGIARSE", 60, LIME, stroke=8)
        if u > 2.2:
            counter(d, lambda v: f"{int(v):,}", 540, 1180, t, st(2) + 2.2, 1.6, 130, CREAM, 610000)
            text(d, (540, 1290), "MUERTES EN 1 AÑO (OMS)", 44, LIME, stroke=6)
    elif i == 3:
        swamp_bg(img, 0.0, cold=0.85)
        d = ImageDraw.Draw(img, "RGBA")
        # tundra
        d.rectangle([0, P(1080), P(W), P(1380)], fill=(225, 238, 245, 255))
        d.polygon([(0, P(1080)), (P(300), P(980)), (P(560), P(1080))], fill=(200, 220, 235, 255))
        d.polygon([(P(500), P(1080)), (P(820), P(960)), (P(W), P(1060)), (P(W), P(1080))], fill=(190, 212, 230, 255))
        caribou(d, 360, 920, 1.0)
        tv = 1.2
        if u < tv + 0.6:
            swarm(img, t, 420, 800, 0.85, sc=0.75, pop=st(3) + tv)
        d = ImageDraw.Draw(img, "RGBA")
        # gotas de sangre / medidor
        fr = eo(clamp((u - 0.4) / 2.2))
        gx, gy0, gy1 = 900, 520, 1040
        d.rounded_rectangle([P(gx - 50), P(gy0), P(gx + 50), P(gy1)], P(40), fill=(255, 255, 255, 200), outline=INK + (255,), width=I(6))
        d.rounded_rectangle([P(gx - 38), P(gy1 - 12 - (gy1 - gy0 - 24) * fr), P(gx + 38), P(gy1 - 12)], P(30), fill=BLOOD + (255,))
        drop(d, gx, gy0 - 80, 34)
        counter(d, lambda v: f"{int(v)} ml", gx, gy1 + 70, t, st(3) + 0.4, 2.2, 64, BLOOD, 300)
        pill(img, 330, 330, "EN EL ÁRTICO", 60, t, st(3) + 0.2, face=ICE, fg=INK)
        text(d, (330, 430), "POR CARIBÚ, CADA DÍA", 44, INK, stroke=0)
        if u > 3.2: stamp(img, "¡SE ACABÓ!", 420, 1240, t, st(3) + 3.2, size=72, rot=-4, face=MAG)
    elif i == 4:
        swamp_bg(img, 0.1, cold=0.4)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "AVES DE LA TUNDRA", 66, CREAM, stroke=8)
        k = eo(clamp((u - 1.2) / 1.0))
        for j in range(10):
            bx = 150 + (j % 5) * 195; by = 520 + (j // 5) * 170
            gone = j % 2 == 1
            a = 255 if not gone else int(255 * (1 - k * 0.8))
            colb = (110, 150, 200) if not gone else tuple(int(c * (1 - k) + g * k) for c, g in zip((110, 150, 200), GREY))
            bird(d, bx, by + 6 * math.sin(t * 4 + j), 1.2, colb, a, flap=math.sin(t * 8 + j))
        if k > 0.3: stamp(img, "−50 %", 540, 900, t, st(4) + 1.6, size=96, rot=4, face=MAG)
        # pez mosquito sin comida
        if u > 2.4:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.rounded_rectangle([P(150), P(1040), P(930), P(1350)], P(40), fill=(20, 90, 110, 255), outline=ICE + (255,), width=I(6))
            fish(dl, 420 + 30 * math.sin(t * 2), 1200, 1.0, t)
            text(dl, (720, 1150), "PEZ", 52, CREAM, stroke=6)
            text(dl, (720, 1215), "MOSQUITO", 52, LIME, stroke=6)
            text(dl, (720, 1290), "SIN COMIDA", 40, CREAM, stroke=5)
            place(img, lay, 540, 1200, back((t - st(4) - 2.4) / 0.4))
    elif i == 5:
        swamp_bg(img, 0.0)
        fireflies(img, t, 1.0, col=(200, 255, 140))
        d = ImageDraw.Draw(img, "RGBA")
        # estanque con nenúfares
        d.ellipse([P(60), P(1020), P(1020), P(1360)], fill=(10, 60, 70, 255))
        for (lx, ly, lr) in ((260, 1150, 70), (520, 1230, 90), (780, 1130, 66), (680, 1290, 50)):
            d.pieslice([P(lx - lr), P(ly - lr * 0.45), P(lx + lr), P(ly + lr * 0.45)], 20, 340, fill=(60, 170, 80, 255))
        d.ellipse([P(500), P(1190), P(540), P(1230)], fill=(255, 150, 200, 255))
        reeds(d, t, base=1050, col=(20, 70, 44))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "¿Y LA NATURALEZA?", 74, CREAM, stroke=8)
        qv = 0.12 * eo(clamp((u - 0.5) / 1.2))
        gauge(img, 540, 760, 230, qv, "IMPACTO", t)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 2.0: stamp(img, "¡APENAS LO NOTARÍA!", 540, 470, t, st(5) + 2.0, size=66, rot=-4, face=EMER)
    elif i == 6:
        swamp_bg(img, 0.2)
        fireflies(img, t, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "SI PUDIERAS BORRAR", 70, CREAM, stroke=8)
        text(d, (540, 420), "SOLO UNO…", 84, LIME, stroke=9)
        def ic_m(lay, dd): mosq(lay, 300, 760, 0.85, t, rot=-4)
        def ic_c(lay, dd): cockroach(dd, 760, 780, 0.75)
        vcard(img, 290, 830, 420, 520, "MOSQUITO", LIME, (14, 40, 30), t, st(6) + 0.2, ic_m)
        vcard(img, 790, 830, 420, 520, "CUCARACHA", (255, 180, 120), (44, 24, 14), t, st(6) + 0.5, ic_c)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 830), "O", 70, MAG, stroke=8)
        if t < en(6) - 1.5: pill(img, 540, 1230, "DIME CUÁL", 66, t, st(6) + 0.9, face=LIME, fg=INK)
        else: pill(img, 540, 1230, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.6, st(2) + 1.0, st(3) + 3.2, st(4) + 1.6, st(5) + 2.0]
