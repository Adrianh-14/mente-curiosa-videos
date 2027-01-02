# ANILLOS — "¿Qué pasaría si…?" la Tierra tuviera anillos como Saturno (se ejecuta dentro de engine/viral.py)
# Paleta: crepúsculo coral — índigo profundo a magenta y durazno en el horizonte, anillos de roca arena/terracota,
# acentos menta y coral (distinta del panal dorado/verde hoja de sinabejas)
INDIGO = (26, 18, 66); MAG = (140, 52, 118); PEACH = (255, 170, 120); CORAL = (255, 104, 92)
MINT = (96, 240, 200); SAND = (238, 210, 160); TERRA = (196, 120, 84); CREAM = (255, 244, 230)

_BG = {}
def dusk_bg(img, k=0.0, night=0.0):
    """k: cuánto 'horizonte cálido' se ve; night: oscurece hacia espacio"""
    key = (round(k, 2), round(night, 2))
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array(INDIGO, float) * (1 - night) + np.array([6, 4, 18.0]) * night
        mid = np.array(MAG, float) * (1 - night) + np.array([30, 16, 60.0]) * night
        low = np.array(PEACH, float) * (1 - night) + np.array([70, 40, 90.0]) * night
        f1 = np.clip(y / 0.62, 0, 1) ** 1.3; f2 = np.clip((y - 0.55) / 0.3, 0, 1)
        arr = top * (1 - f1)[..., None] + mid * f1[..., None]
        arr = arr * (1 - f2 * k)[..., None] + low * (f2 * k)[..., None]
        g = np.exp(-((x * 1.1) ** 2 + ((y - 0.45) * 2.2) ** 2))[..., None]
        arr = arr + g * np.array([40, 20, 50.0])
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

RS = np.random.RandomState(11)
STARS = [(RS.rand() * W, 250 + RS.rand() * 1050, 1.5 + 2 * RS.rand(), RS.rand() * 6.28) for _ in range(90)]
def starfield(d, t, a=1.0, ymax=1350):
    for x, y, r, ph in STARS:
        if y > ymax: continue
        aa = int(a * (130 + 110 * math.sin(t * 2.2 + ph)))
        if aa > 8: d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 240, 230, aa))

# anillos de roca alrededor de la Tierra
RINGS = [(1.30, 1.55, (150, 100, 76), 150), (1.55, 1.98, SAND, 235), (1.98, 2.05, None, 0), (2.05, 2.28, (214, 160, 112), 220)]
_RL = {}
def _ring_layers(R, inc):
    key = (int(R), round(inc, 3))
    if key in _RL: return _RL[key]
    S2 = int(P(R * 2.4))
    lay = Image.new("RGBA", (S2 * 2, S2), (0, 0, 0, 0)); cx = S2; cy = S2 / 2
    d = ImageDraw.Draw(lay)
    for a0, a1, col, al in reversed(RINGS):
        rx, ryy = P(R * a1), max(P(R * a1 * inc), 1.5)
        d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], fill=(col + (al,)) if col else (0, 0, 0, 0))
    for k in range(20):
        a = 1.32 + k * 0.047
        rx, ryy = P(R * a), max(P(R * a * inc), 1)
        d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], outline=(90, 50, 36, 60 if k % 2 else 30), width=max(1, I(1.4)))
    rx, ryy = P(R * 1.28), max(P(R * 1.28 * inc), 1)
    d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], fill=(0, 0, 0, 0))
    bk = lay.copy(); ImageDraw.Draw(bk).rectangle([0, cy, lay.width, lay.height], fill=(0, 0, 0, 0))
    fr = lay.copy(); ImageDraw.Draw(fr).rectangle([0, 0, lay.width, cy], fill=(0, 0, 0, 0))
    _RL[key] = (bk, fr); return bk, fr

def ringed_earth(img, cx, cy, R, rot, tilt=-20, inc=0.26, alpha=1.0, kind="earth"):
    bk, fr = _ring_layers(R, inc)
    def put(l):
        if alpha < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
        l = l.rotate(-tilt, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(l, (int(P(cx) - l.width / 2), int(P(cy) - l.height / 2)))
    put(bk)
    put_sphere(img, cx, cy, R, rot, kind=kind, atmo=(120, 190, 255))
    put(fr)

def ground(d, y=1180, col=(24, 14, 40)):
    pts = [(P(-10), P(1400))]
    for k in range(0, 23):
        x = k * 50; yy = y + 30 * math.sin(k * 0.9) + 18 * math.sin(k * 2.3)
        pts.append((P(x), P(yy)))
    pts.append((P(1090), P(1400)))
    d.polygon(pts, fill=col + (255,))
    # casitas y palmeras en silueta
    for hx in (170, 300, 820):
        d.rectangle([P(hx - 40), P(y - 20), P(hx + 40), P(y + 60)], fill=col + (255,))
        d.polygon([(P(hx - 52), P(y - 20)), (P(hx), P(y - 66)), (P(hx + 52), P(y - 20))], fill=col + (255,))
        d.rectangle([P(hx - 12), P(y + 6), P(hx + 12), P(y + 30)], fill=(255, 200, 120, 255))
    for px in (560, 960):
        d.line([P(px), P(y + 40), P(px + 20), P(y - 150)], fill=col + (255,), width=I(14))
        for a in range(6):
            an = a * 1.05 + 0.3
            d.line([P(px + 20), P(y - 150), P(px + 20 + 90 * math.cos(an)), P(y - 150 + 40 * math.sin(an) - 10)], fill=col + (255,), width=I(10))

def sky_arch(img, cx, cy, rx, ry, a=1.0, width=60):
    """arco de anillos cruzando el cielo (parte superior de una elipse)"""
    lay = layer(); d = ImageDraw.Draw(lay)
    bands = [(0, 0.34, (150, 100, 76), 170), (0.34, 0.8, SAND, 235), (0.86, 1.0, (214, 160, 112), 215)]
    for f0, f1, col, al in bands:
        for j in range(int(width * (f1 - f0))):
            o = width * f0 + j
            d.arc([P(cx - rx - o), P(cy - ry - o), P(cx + rx + o), P(cy + ry + o)], 180, 360, fill=col + (int(al * a),), width=I(1.6))
    img.alpha_composite(lay)
    dd = ImageDraw.Draw(img, "RGBA")
    glow(dd, cx, cy - ry - width / 2, 120, SAND, int(40 * a), 5)

def rocks(d, cx, cy, t, n=14, R=260, seed=4):
    r2 = np.random.RandomState(seed)
    for k in range(n):
        an = r2.rand() * 6.28 + t * (0.25 + 0.2 * r2.rand()); rr = R * (0.6 + 0.5 * r2.rand())
        x, y = cx + math.cos(an) * rr, cy + math.sin(an) * rr * 0.55; s = 14 + 26 * r2.rand()
        pts = [(P(x + s * math.cos(a_ + an) * (0.7 + 0.3 * math.sin(a_ * 3 + k))), P(y + s * math.sin(a_ + an) * (0.7 + 0.3 * math.cos(a_ * 2 + k)))) for a_ in np.linspace(0, 6.28, 7)[:-1]]
        d.polygon(pts, fill=(TERRA if k % 2 else (150, 100, 76)) + (255,))
        d.line(pts[:3], fill=SAND + (255,), width=I(3))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        dusk_bg(img, 0.0, 0.55)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t)
        s = 1.0 + 0.06 * eo(clamp(t / max(0.5, en(0))))
        ringed_earth(img, 540, 840, 200 * s, t * 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, CREAM, stroke=8)
        pill(img, 540, 410, "LA TIERRA TUVIERA ANILLOS", 50, t, 0.0, face=MINT, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡COMO SATURNO!", 540, 1250, t, en(0) - 0.8, size=80, rot=-5, face=CORAL)
    elif i == 1:
        dusk_bg(img, 0.6, 0.15)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t, 0.6, 700)
        # curvatura de la Tierra abajo, avión bajito y banda de rocas arriba
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.ellipse([P(-900), P(1150), P(1980), P(3400)], fill=(40, 110, 170, 255))
        dl.ellipse([P(-900), P(1150), P(1980), P(3400)], outline=(140, 210, 255, 200), width=I(14))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        plane(d, 300 + 60 * u, 1105, 0.55)
        text(d, (300 + 60 * u, 1040), "AVIÓN · 11 KM", 34, CREAM, stroke=5)
        k = eo(clamp((u - 0.2) / 1.2))
        d.rectangle([0, P(640 - 60 * k), P(W), P(640 + 60 * k)], fill=(120, 80, 60, int(120 * k)))
        rocks(d, 540, 640, t, 18, 520, 7)
        d.line([P(900), P(1100), P(900), P(720)], fill=MINT + (255,), width=I(6))
        d.polygon([(P(880), P(735)), (P(900), P(700)), (P(920), P(735))], fill=MINT + (255,))
        counter(d, lambda v: f"{int(v):,} KM", 540, 330, t, st(1) + 0.3, 2.2, 112, MINT, 1000)
        text(d, (540, 445), "DE ALTURA", 50, CREAM, stroke=6)
        if u > 3.2: stamp(img, "¡DE ROCA, NO DE HIELO!", 540, 1250, t, st(1) + 3.2, size=64, rot=4, face=CORAL)
    elif i == 2:
        kk = clamp((u - 1.8) / 1.2)
        dusk_bg(img, 1.0 - kk, 0.2 + 0.7 * kk)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t, kk, 1100)
        if kk < 1:
            sx, sy = 200, 700 + 380 * kk
            glow(d, sx, sy, 140, (255, 220, 150), int(160 * (1 - kk)), 6)
            ls = layer(); ImageDraw.Draw(ls).ellipse([P(sx - 60), P(sy - 60), P(sx + 60), P(sy + 60)], fill=(255, 214, 110, int(255 * (1 - kk))))
            img.alpha_composite(ls)
        sky_arch(img, 540, 1250, 700, 620, 1.0, 96)
        d = ImageDraw.Draw(img, "RGBA")
        ground(d)
        lab = "DE DÍA" if u < 2.4 else "DE NOCHE"
        timechip(img, lab, t, st(2) + (0.1 if u < 2.4 else 2.4), y=330, col=(PEACH if u < 2.4 else MINT))
        if u > 3.4: stamp(img, "¡SIEMPRE AHÍ!", 540, 1290, t, st(2) + 3.4, size=78, rot=-4, face=CORAL)
    elif i == 3:
        dusk_bg(img, 0.8, 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        # panel superior: arco gigante
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([P(60), P(260), P(1020), P(780)], P(36), fill=(30, 20, 70, 255))
        img.alpha_composite(lay)
        a1 = back((u - 0.1) / 0.4)
        if a1 > 0:
            lay = layer(); dl = ImageDraw.Draw(lay)
            for j in range(40):
                o = j
                col = SAND if 10 < j < 30 else (214, 160, 112)
                dl.arc([P(120 - o), P(420 - o), P(960 + o), P(1100 + o)], 180, 360, fill=col + (230,), width=I(1.6))
            mk = Image.new("L", lay.size, 0); ImageDraw.Draw(mk).rounded_rectangle([P(60), P(260), P(1020), P(780)], P(36), fill=255)
            lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(mk))))
            img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([P(60), P(700), P(1020), P(780)], fill=(24, 14, 40, 255))
        text(d, (540, 740), "LEJOS DEL ECUADOR", 44, SAND, stroke=5)
        # panel inferior: línea recta
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([P(60), P(820), P(1020), P(1340)], P(36), fill=(70, 36, 90, 255))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 2.4:
            k = eo(clamp((u - 2.4) / 0.8))
            glow(d, 540, 1260 - 190 * k, 60, SAND, 120, 5)
            d.rectangle([P(530), P(1260 - 380 * k), P(550), P(1260)], fill=SAND + (255,))
        d.rectangle([P(60), P(1260), P(1020), P(1340)], fill=(24, 14, 40, 255))
        text(d, (540, 1300), "EN EL ECUADOR", 44, MINT, stroke=5)
        if u > 3.6: stamp(img, "¡DEPENDE DE DÓNDE VIVAS!", 540, 820, t, st(3) + 3.6, size=58, rot=-3, face=CORAL)
    elif i == 4:
        dusk_bg(img, 0.0, 0.7)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t, 0.8)
        sun(d, 130, 560, 90, t)
        ringed_earth(img, 600, 820, 200, t * 0.25, tilt=-24)
        # sombra de los anillos sobre el hemisferio en invierno
        k = eo(clamp((u - 0.5) / 1.0))
        if k > 0:
            lay = layer(); dl = ImageDraw.Draw(lay)
            dl.ellipse([P(400), P(820), P(800), P(1020)], fill=(10, 6, 30, int(170 * k)))
            mk = Image.new("L", lay.size, 0); ImageDraw.Draw(mk).ellipse([P(400), P(620), P(800), P(1020)], fill=255)
            lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(mk))))
            img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 1.2: pill(img, 600, 1110, "SOMBRA", 44, t, st(4) + 1.2, face=(40, 30, 80), fg=MINT)
        thermo(d, 960, 860, 0.8 - 0.55 * eo(clamp((u - 1.0) / 2.0)), "", MINT)
        snow(d, t, 30, 5, int(200 * k))
        text(d, (540, 320), "INVIERNOS MÁS", 76, CREAM, stroke=8)
        text(d, (540, 420), "OSCUROS Y FRÍOS", 76, MINT, stroke=8)
        if u > 3.1: stamp(img, "¡BRRR!", 540, 1250, t, st(4) + 3.1, size=88, rot=5, face=CORAL)
    elif i == 5:
        dusk_bg(img, 0.0, 0.4)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t)
        a = clamp((u - 0.3) / 1.5)
        ringed_earth(img, 540, 860, 220, t * 0.3, tilt=-12, inc=0.22, alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        # 21 cráteres junto al ecuador
        r3 = np.random.RandomState(21); n = int(21 * clamp((u - 1.4) / 2.2))
        for k in range(n):
            x = 540 + (r3.rand() * 2 - 1) * 180; y = 860 + (r3.rand() * 2 - 1) * 60
            glow(d, x, y, 22, CORAL, 180, 4)
            d.ellipse([P(x - 8), P(y - 8), P(x + 8), P(y + 8)], fill=CREAM + (255,))
        if n: pill(img, 540, 1180, f"{n} CRÁTERES JUNTO AL ECUADOR", 40, t, st(5) + 1.4, face=MINT, fg=INK)
        counter(d, lambda v: f"{int(v)} MILLONES", 540, 320, t, st(5) + 0.2, 2.0, 100, SAND, 466)
        text(d, (540, 430), "DE AÑOS ATRÁS", 50, CREAM, stroke=6)
        if u > 4.0: stamp(img, "¡PUDO SER REAL!", 540, 1285, t, st(5) + 4.0, size=72, rot=-4, face=CORAL)
    elif i == 6:
        dusk_bg(img, 0.5, 0.4)
        d = ImageDraw.Draw(img, "RGBA"); starfield(d, t)
        text(d, (540, 320), "¿QUÉ PREFIERES?", 90, CREAM, stroke=9)
        ringed_earth(img, 270, 800, 105, t * 0.3, tilt=-18)
        put_sphere(img, 830, 800, 130, t * 0.2, "moon", atmo=(200, 200, 230))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (270, 1010), "ANILLOS", 66, SAND, stroke=7)
        text(d, (830, 1010), "LUNA", 66, MINT, stroke=7)
        text(d, (585, 800), "O", 90, CORAL, stroke=8)
        if t < en(6) - 1.5: pill(img, 540, 1250, "DIME CUÁL", 66, t, st(6) + 0.6, face=MINT, fg=INK)
        else: pill(img, 540, 1250, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.2, st(2) + 3.4, st(3) + 3.6, st(4) + 3.1, st(5) + 4.0]
