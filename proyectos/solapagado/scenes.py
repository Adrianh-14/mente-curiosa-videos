# SOL APAGADO — "¿Qué pasaría si…?" (se ejecuta dentro de engine/viral.py)
# Paleta: noche que se congela — índigo / azul hielo / cian sobre negro, Sol dorado que se apaga a gris
# (distinta del atardecer verde-naranja del Cretácico de asteroide)
ICE = (170, 235, 255); ICE2 = (90, 170, 230); FROST = (225, 245, 255); INDI = (40, 30, 110)
GOLD = (255, 196, 60); EMBER = (255, 110, 40); VIOL = (150, 110, 255); MICRO = (120, 255, 170)

_NB = {}
def night_bg(img, cold=0.0, hz=None):
    key = (round(cold, 1), hz)
    if key not in _NB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([2, 3, 14.0]); mid = np.array([22, 16, 70.0]); bot = np.array([20, 60, 120.0])
        top = top * (1 - cold) + np.array([4, 10, 22.0]) * cold
        mid = mid * (1 - cold) + np.array([14, 40, 80.0]) * cold
        f = np.clip(y, 0, 1)
        arr = top * (1 - f)[..., None] + mid * f[..., None]
        if hz is not None:
            g = np.exp(-((y - hz) * 9) ** 2)
            arr = arr + g[..., None] * (bot * 0.8)
        neb = np.exp(-(((x - 0.45) ** 2) * 3 + ((y - 0.3) * 4) ** 2))[..., None] * np.array([60, 30, 110.0])
        neb += np.exp(-(((x + 0.5) ** 2) * 4 + ((y - 0.6) * 5) ** 2))[..., None] * np.array([10, 60, 100.0])
        arr = arr + neb * 0.6
        r = np.random.RandomState(8); stl = np.zeros((h, w))
        for k in range(260):
            sx, sy = int(r.rand() * w), int(r.rand() * h * 0.8); stl[sy, sx] = 0.4 + 0.6 * r.rand()
        arr = arr + stl[..., None] * np.array([230, 240, 255.0])
        _NB[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_NB[key], (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    r2 = np.random.RandomState(12)
    for k in range(14):
        sx, sy = r2.rand() * W, 260 + r2.rand() * 900
        a = int(110 + 110 * math.sin(_T[0] * 2.2 + k * 1.3))
        d.ellipse([P(sx - 3), P(sy - 3), P(sx + 3), P(sy + 3)], fill=(220, 240, 255, max(0, a)))

_T = [0.0]

_SUNI = {}
def sun_disc(R):
    if R not in _SUNI:
        Rp = int(R * K)
        ys, xs = np.mgrid[-Rp:Rp, -Rp:Rp].astype(float) + 0.5
        rr = np.sqrt(xs ** 2 + ys ** 2) / Rp
        rs = np.random.RandomState(7)
        n = rs.rand(max(2, Rp // 6), max(2, Rp // 6))
        n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((2 * Rp, 2 * Rp), Image.BICUBIC), float) / 255
        f = np.clip(rr, 0, 1) ** 1.8
        c0 = np.array([255, 252, 220.0]); c1 = np.array([255, 140, 20.0])
        col = c0 * (1 - f)[..., None] + c1 * f[..., None]
        col = col * (0.88 + 0.12 * n)[..., None]
        a = np.clip((1 - rr) * Rp / 1.5, 0, 1) * 255
        _SUNI[R] = Image.fromarray(np.dstack([np.clip(col, 0, 255), a]).astype("uint8"), "RGBA")
    return _SUNI[R]

def dead_sun(img, x, y, R, k, t):
    """Sol: k=0 encendido, k=1 apagado (gris oscuro)"""
    d = ImageDraw.Draw(img, "RGBA")
    if k < 0.98:
        glow(d, x, y, R * 1.1, (255, 170, 50), int(230 * (1 - k)), 10)
    lay = layer()
    sd = sun_disc(R); lay.alpha_composite(sd, (int(P(x) - sd.width / 2), int(P(y) - sd.height / 2)))
    if k > 0.01:
        dl = layer(); dd = ImageDraw.Draw(dl, "RGBA")
        dd.ellipse([P(x - R * 1.01), P(y - R * 1.01), P(x + R * 1.01), P(y + R * 1.01)], fill=(28, 26, 40, int(245 * k)))
        lay.alpha_composite(dl)
    img.alpha_composite(lay)
    if k > 0.5:
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([P(x - R), P(y - R), P(x + R), P(y + R)], outline=(120, 110, 150, int(255 * (k - 0.5) * 2)), width=I(4))

def frozen_earth(img, x, y, R, rot, ice):
    put_sphere(img, x, y, R, rot, "earth", atmo=(120, 200, 255))
    if ice > 0.01:
        if "ice" not in TEX:
            if "earth" not in TEX: TEX["earth"] = make_tex("earth")
            e = TEX["earth"]
            n = (e.sum(-1) / 3.0) / 255.0
            TEX["ice"] = np.clip(np.stack([200 + 50 * n, 228 + 27 * n, 245 + 10 * n], -1), 0, 255)
        lay = layer(); put_sphere(lay, x, y, R, rot, "ice", atmo=ICE)
        place(img, lay, x, y, 1.0, 0, ice)

def ground(img, y0, ice, t, sea=True):
    """horizonte nocturno: tierra a los lados y mar al centro que se congela desde las orillas"""
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    pts = [(P(x), P(y0 + 18 * math.sin(x / 90) + 10 * math.sin(x / 31))) for x in range(0, W + 10, 10)]
    dl.polygon(pts + [(P(W), P(H)), (0, P(H))], fill=(18, 26, 50, 255))
    if sea:
        top = y0 + 70
        dl.rectangle([P(0), P(top), P(W), P(1380)], fill=(16, 50, 90, 255))
        for k in range(7):
            yy = top + 30 + k * 45 + 6 * math.sin(t * 2 + k)
            dl.line([P(40), P(yy), P(W - 40), P(yy)], fill=(60, 130, 190, 90), width=I(4))
        # hielo que avanza desde ambos lados
        wv = 540 * ice
        if wv > 2:
            for side in (0, 1):
                x0, x1 = (0, wv) if side == 0 else (W - wv, W)
                dl.rectangle([P(x0), P(top), P(x1), P(1380)], fill=(205, 235, 250, 255))
                for k in range(8):
                    cx = x0 + (x1 - x0) * (k + 0.5) / 8
                    dl.line([P(cx - 30), P(top + 40 + k * 30), P(cx + 40), P(top + 90 + k * 28)], fill=(150, 200, 235, 255), width=I(4))
            edge = 540 - wv if True else 0
        dl.line([P(0), P(top), P(W), P(top)], fill=(140, 200, 240, 255), width=I(5))
    img.alpha_composite(lay)

def vent(d, x, y, t):
    d.polygon([(P(x - 90), P(y)), (P(x - 26), P(y - 150)), (P(x + 26), P(y - 150)), (P(x + 90), P(y))], fill=(40, 36, 48, 255))
    glow(d, x, y - 160, 60 + 8 * math.sin(t * 5), EMBER, 200)
    for k in range(6):
        ph = (t * 0.7 + k / 6) % 1
        yy = y - 160 - ph * 260; xx = x + 20 * math.sin(t * 2 + k)
        r = 20 + 40 * ph
        d.ellipse([P(xx - r), P(yy - r), P(xx + r), P(yy + r)], fill=(70, 60, 80, int(150 * (1 - ph))))

def microbe(d, x, y, s, t, ph):
    pts = []
    for k in range(16):
        a = k / 16 * 6.283
        rr = (1 + 0.15 * math.sin(a * 3 + t * 6 + ph)) * 26 * s
        pts.append((P(x + math.cos(a) * rr * 1.4), P(y + math.sin(a) * rr)))
    d.polygon(pts, fill=MICRO + (255,))
    d.ellipse([P(x - 8 * s), P(y - 8 * s), P(x + 8 * s), P(y + 8 * s)], fill=(30, 120, 80, 255))
    for k in range(3):
        a = math.pi + (k - 1) * 0.4
        d.line([P(x + math.cos(a) * 36 * s), P(y + math.sin(a) * 26 * s), P(x + math.cos(a) * 60 * s), P(y + math.sin(a) * 26 * s + 10 * math.sin(t * 9 + k))], fill=MICRO + (255,), width=I(4))

def dead_plant(d, x, y, s, k):
    col = (int(60 + 70 * k), int(170 - 90 * k), int(80 - 20 * k))
    d.line([P(x), P(y), P(x + 20 * k * s), P(y - 150 * s)], fill=(90, 70, 50, 255), width=I(10 * s))
    for j, (dx, dy) in enumerate(((-50, -120), (50, -100), (-40, -70), (40, -50))):
        droop = 60 * k
        d.ellipse([P(x + dx * s - 26 * s), P(y + (dy + droop) * s - 14 * s), P(x + dx * s + 26 * s), P(y + (dy + droop) * s + 14 * s)], fill=col + (255,))

def shiver_fig(img, x, y, s, t, col=VIOL):
    figure(img, x + 3 * math.sin(t * 40), y, s, col=col, arms=0.15)

def SCENE(i, img, t, q):
    _T[0] = t
    u = t - st(i)
    if i == 0:
        night_bg(img, 0.0)
        # el Sol parpadea y se apaga
        fl = 0.5 + 0.5 * math.sin(t * 9) * math.sin(t * 3.3)
        k = 0.03 + 0.17 * fl if t < en(0) - 0.8 else min(1.0, 0.5 + (t - (en(0) - 0.8)) * 1.6)
        dead_sun(img, 540, 830, 330, k, t)
        frozen_earth(img, 860, 1230, 85, t * 0.4, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, YEL, stroke=8)
        pill(img, 540, 420, "EL SOL SE APAGARA", 60, t, 0.1, face=GOLD, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡SE APAGÓ!", 540, 1240, t, en(0) - 0.8, size=82, rot=-5, face=VIOL)
    elif i == 1:
        night_bg(img, 0.1)
        dead_sun(img, 200, 760, 150, 1.0, t)
        frozen_earth(img, 850, 760, 90, t * 0.4, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        # el último rayo de luz viaja hacia la Tierra
        q1 = clamp((u - 0.2) / 4.6)
        x_tail = 350 + (750 - 350) * q1
        if q1 < 0.99:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.rectangle([P(x_tail), P(735), P(760), P(785)], fill=GOLD + (200,))
            img.alpha_composite(lay)
            d = ImageDraw.Draw(img, "RGBA")
            glow(d, x_tail, 760, 40, GOLD, 160)
            glow(d, 780, 760, 60, (255, 230, 150), int(150 * (1 - q1)))
        rem = 500 * (1 - eo(clamp((u - 0.2) / 4.6)))
        text(d, (540, 1060), f"{int(rem // 60)}:{int(rem % 60):02d}", 150, YEL, stroke=10)
        pill(img, 540, 1220, "LO QUE TARDA SU LUZ", 48, t, st(1) + 0.5, face=GOLD, fg=INK)
        if u > 0.6: text(d, (850, 610), "TÚ: TODO NORMAL", 34, WHITE, stroke=5)
        figure(img, 850, 905, 0.22, col=ICE2, wave=True, t=t)
    elif i == 2:
        night_bg(img, 0.2)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, R = 540, 820, 330
        # órbita punteada
        for k in range(60):
            a0 = k * 6
            d.arc([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], a0, a0 + 3, fill=(150, 160, 220, 160), width=I(5))
        dead_sun(img, cx, cy, 70, 1.0, t)
        # la Tierra sale por la tangente (parte desde arriba-izquierda hacia la derecha)
        q2 = eo(clamp((u - 0.2) / 3.6)) if u > 0 else 0
        sx, sy = cx, cy - R
        ex, ey = sx + 360 * q2, sy + 0
        d = ImageDraw.Draw(img, "RGBA")
        if q2 > 0.02:
            for j in range(9):
                ly = ey - 60 + j * 15
                d.line([P(sx - 40), P(ly), P(ex - 90), P(ly)], fill=(140, 220, 255, 70 + 10 * j % 60), width=I(4))
        d.line([P(sx), P(sy), P(sx + 600), P(sy)], fill=(255, 255, 255, 60), width=I(3))
        frozen_earth(img, ex, ey, 70, t * 0.6, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} KM/H", 540, 1220, t, st(2) + 0.4, 2.8, 96, YEL, 107000)
        if u > 1.2: pill(img, 540, 1080, "EN LÍNEA RECTA", 50, t, st(2) + 1.2, face=ICE, fg=INK)
        if u > 3.2: stamp(img, "¡SIN ÓRBITA!", 540, 660, t, st(2) + 3.2, size=60, rot=4, face=VIOL)
    elif i == 3:
        night_bg(img, 0.5, hz=0.5)
        ice = eo(clamp((u - 0.3) / 4.6))
        ground(img, 900, ice, t)
        d = ImageDraw.Draw(img, "RGBA")
        snow(d, t, n=50, a=200)
        tq = 1 - 0.75 * eo(clamp((u - 0.2) / 4.5))
        thermo(d, 170, 600, tq, "", ICE2 if tq < 0.6 else EMBER)
        temp = 15 - 35 * eo(clamp((u - 0.2) / 4.5))
        text(d, (620, 560), f"{int(temp)} °C", 120, ICE, stroke=9)
        day = 1 + int(6 * clamp((u - 0.2) / 4.5))
        timechip(img, f"DÍA {day}", t, st(3) + 0.1, y=330, col=ICE)
        if u > 1.0: pill(img, 620, 720, "-20 °C CADA DÍA", 50, t, st(3) + 1.0, face=ICE, fg=INK)
        shiver_fig(img, 620, 850, 0.3, t)
        if u > 3.6: stamp(img, "¡EL MAR SE CONGELA!", 540, 1250, t, st(3) + 3.6, size=56, rot=-4, face=VIOL)
    elif i == 4:
        night_bg(img, 0.8)
        ice = eo(clamp((u - 0.1) / 2.4))
        frozen_earth(img, 540, 840, 340, t * 0.25, ice)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(10):
            a = k / 10 * 6.283 + t * 0.3
            glow(d, 540 + math.cos(a) * 380, 840 + math.sin(a) * 380, 10, ICE, int(120 * ice))
        timechip(img, "1 AÑO DESPUÉS", t, st(4) + 0.1, y=330, col=ICE)
        counter(d, lambda v: f"{int(v)} °C", 540, 1290, t, st(4) + 0.3, 2.2, 130, ICE, -73)
        if u > 2.5: stamp(img, "¡TODO CONGELADO!", 540, 470, t, st(4) + 2.5, size=60, rot=-4, face=VIOL)
    elif i == 5:
        night_bg(img, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        # corte: capa de hielo arriba, mar oscuro, volcán en el fondo
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rectangle([0, P(560), P(W), P(1380)], fill=(8, 22, 46, 255))
        dl.rectangle([0, P(500), P(W), P(600)], fill=(205, 235, 250, 255))
        for k in range(12): dl.line([P(k * 95), P(510), P(k * 95 + 50), P(590)], fill=(150, 200, 235, 255), width=I(4))
        dl.polygon([(0, P(1380)), (0, P(1290))] + [(P(x), P(1290 + 25 * math.sin(x / 70))) for x in range(0, W + 10, 20)] + [(P(W), P(1380))], fill=(30, 26, 36, 255))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        # plantas que mueren sobre el hielo
        pk = eo(clamp((u - 0.2) / 1.6))
        for j, x in enumerate((200, 420, 660, 880)): dead_plant(d, x, 500, 0.9, pk)
        vent(d, 540, 1300, t)
        sv = clamp((u - 1.8) / 0.8)
        if sv > 0:
            for j, (mx, my) in enumerate(((330, 1130), (750, 1120), (400, 1240), (690, 1240), (240, 1230))):
                microbe(d, mx + 8 * math.sin(t * 2 + j), my + 6 * math.cos(t * 3 + j), 1.5 * sv, t, j)
        if u > 0.6: pill(img, 540, 340, "PLANTAS: MUERTAS", 50, t, st(5) + 0.6, face=(120, 110, 140), fg=WHITE)
        if u > 2.0: pill(img, 540, 760, "SOLO ELLOS SOBREVIVEN", 52, t, st(5) + 2.0, face=MICRO, fg=INK)
        if u > 3.2: stamp(img, "¡JUNTO A VOLCANES!", 540, 900, t, st(5) + 3.2, size=54, rot=4, face=EMBER)
    elif i == 6:
        night_bg(img, 0.6, hz=0.55)
        ground(img, 1050, 1.0, t)
        d = ImageDraw.Draw(img, "RGBA")
        snow(d, t, n=40, a=180)
        dead_sun(img, 910, 800, 70, 1.0, t)
        d = ImageDraw.Draw(img, "RGBA")
        # fogata pequeña y figura temblando
        glow(d, 470, 1010, 70 + 6 * math.sin(t * 8), EMBER, 170)
        d.polygon([(P(440), P(1040)), (P(470), P(960 - 10 * math.sin(t * 10))), (P(500), P(1040))], fill=(255, 170, 60, 255))
        shiver_fig(img, 340, 960, 0.42, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "¿CUÁNTOS DÍAS", 84, WHITE, stroke=9)
        text(d, (540, 440), "AGUANTARÍAS TÚ?", 88, ICE, stroke=9)
        if t < en(6) - 1.5: pill(img, 540, 600, "DIME EL NÚMERO", 64, t, st(6) + 0.6, face=GOLD, fg=INK)
        else: pill(img, 540, 600, "SÍGUEME PARA MÁS", 64, t, en(6) - 1.5, face=VIOL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(2) + 3.2, st(3) + 3.6, st(4) + 2.5, st(5) + 3.2]
