# URANO — "Supongamos que…" Parte 1 (se ejecuta dentro de engine/viral.py)
# Paleta: abismo aguamarina — negro esmeralda a violeta oscuro, Urano cian pálido, acentos menta y ámbar
MINT = (120, 255, 214); AQUA = (110, 220, 230); PALE = (200, 246, 246); AMBER = (255, 176, 60)
CORAL = (255, 96, 110); ICE = (190, 235, 255); VIOLET = (120, 70, 200); DEEP = (2, 16, 20)

# textura propia de Urano: bandas tenues cian
def _utex(w=512, h=256):
    r = np.random.RandomState(8)
    n = np.asarray(Image.fromarray((r.rand(16, 64) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    lat = np.linspace(90, -90, h)[:, None] + 0 * n
    b = np.sin(np.radians(lat) * 6 + n * 1.5) * 0.5 + 0.5
    col = np.stack([150 + 30 * b + 20 * n, 225 + 18 * b, 228 + 14 * b], -1)
    pole = np.clip((np.abs(lat) - 55) / 30, 0, 1)[..., None]
    col = col * (1 - pole * 0.25) + np.array([230, 255, 255.0]) * pole * 0.25
    return np.clip(col, 0, 255)
TEX["urano"] = _utex()

def put_urano(img, cx, cy, R, rot, tilt=82, rings=True, light=(-0.6, -0.3, 0.75)):
    hl = halo(R, (90, 220, 220)); img.alpha_composite(hl, (int(P(cx) - hl.width / 2), int(P(cy) - hl.height / 2)))
    sp = sphere(R, rot, "urano", light, atmo=(140, 240, 235)).rotate(tilt, resample=Image.BICUBIC)
    if rings:
        rl = layer(); d = ImageDraw.Draw(rl, "RGBA")
        for k, (f, a, wd) in enumerate(((1.45, 110, 3), (1.6, 160, 5), (1.72, 90, 3))):
            d.ellipse([P(cx - R * 0.32 * f), P(cy - R * f), P(cx + R * 0.32 * f), P(cy + R * f)], outline=PALE + (a,), width=I(wd))
        rl = rl.rotate(tilt - 90, center=(P(cx), P(cy)), resample=Image.BICUBIC)
        img.alpha_composite(rl)
    img.alpha_composite(sp, (int(P(cx) - sp.width / 2), int(P(cy) - sp.height / 2)))
    if rings:  # mitad delantera del anillo por encima del planeta
        fl = layer(); d = ImageDraw.Draw(fl, "RGBA")
        for f, a, wd in ((1.45, 110, 3), (1.6, 170, 5), (1.72, 90, 3)):
            d.arc([P(cx - R * 0.32 * f), P(cy - R * f), P(cx + R * 0.32 * f), P(cy + R * f)], -70, 70, fill=PALE + (a,), width=I(wd))
        fl = fl.rotate(tilt - 90, center=(P(cx), P(cy)), resample=Image.BICUBIC)
        img.alpha_composite(fl)

_UB = {}
def abyss(img, t, glowc=(10, 70, 70), seed=1, dark=0.0):
    key = (glowc, seed)
    if key not in _UB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([4, 4, 18.0]); bot = np.array([2, 18, 22.0])
        arr = top * (1 - y)[..., None] + bot * y[..., None] + 0 * x[..., None]
        g = np.exp(-((x * 0.9) ** 2 + ((y - 0.45) * 2.0) ** 2))[..., None]
        arr = arr + g * np.array(glowc, float)
        vio = np.exp(-(((x + 0.7) * 1.4) ** 2 + ((y - 0.15) * 3) ** 2))[..., None]
        arr = arr + vio * np.array([40, 16, 70.0])
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(sl)
        r = np.random.RandomState(40 + seed)
        for k in range(300):
            sx, sy = r.rand() * W * K, r.rand() * H * K; m = r.rand() ** 4; rad = 1.2 + 4 * m
            tint = [(255, 255, 255), (180, 255, 230), (220, 200, 255)][k % 3]
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (int(80 + 160 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _UB[key] = im
    img.paste(_UB[key], (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))
    d = ImageDraw.Draw(img, "RGBA"); r2 = np.random.RandomState(9)
    for k in range(16):
        x, y = r2.rand() * W, 260 + r2.rand() * 1050
        a = int(130 + 120 * math.sin(t * 2.2 + k * 1.3)); rr = 2.5 + 2 * r2.rand()
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(180, 255, 230, a))

def ice_ground(img, y0=1180, t=0, lit=1.0):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    pts = [(P(-10), P(H))]
    for k in range(0, 1100, 40):
        pts.append((P(k), P(y0 + 22 * math.sin(k * 0.013) + 14 * math.sin(k * 0.041))))
    pts.append((P(1100), P(H)))
    c = tuple(int(v * lit) for v in (70, 140, 150))
    d.polygon(pts, fill=c + (255,))
    d.line(pts[1:-1], fill=tuple(int(v * lit) for v in (170, 240, 240)) + (255,), width=I(5))
    img.alpha_composite(lay)

def light_pulse(img, x0, y0, x1, y1, k):
    d = ImageDraw.Draw(img, "RGBA")
    d.line([P(x0), P(y0), P(x1), P(y1)], fill=AMBER + (70,), width=I(3))
    for j in range(5):
        kk = clamp(k - j * 0.025)
        x = x0 + (x1 - x0) * kk; y = y0 + (y1 - y0) * kk
        glow(d, x, y, 22 - j * 3, AMBER, 200 - j * 35)
    x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k
    d.ellipse([P(x - 9), P(y - 9), P(x + 9), P(y + 9)], fill=(255, 250, 220, 255))

def axis(d, cx, cy, L, ang, col, wd=6):
    a = math.radians(ang); dx, dy = math.sin(a) * L, -math.cos(a) * L
    d.line([P(cx - dx), P(cy - dy), P(cx + dx), P(cy + dy)], fill=col + (230,), width=I(wd))

def wind_streaks(d, t, n=26, col=MINT, sp=1600, y0=300, y1=1340, a=170, seed=4):
    r = np.random.RandomState(seed)
    for k in range(n):
        y = y0 + r.rand() * (y1 - y0); L_ = 90 + 220 * r.rand(); v = sp * (0.6 + 0.8 * r.rand())
        x = (r.rand() * 1600 + t * v) % 1600 - 300
        d.line([P(x), P(y), P(x + L_), P(y + 6 * math.sin(t * 3 + k))], fill=col + (int(a * (0.5 + 0.5 * r.rand())),), width=I(3 + 4 * r.rand()))

def frost(d, cx, cy, r, a):
    for k in range(6):
        an = k * math.pi / 3
        x1, y1 = cx + math.cos(an) * r, cy + math.sin(an) * r
        d.line([P(cx), P(cy), P(x1), P(y1)], fill=ICE + (a,), width=I(max(2, r / 9)))
        for f in (0.45, 0.7):
            mx, my = cx + math.cos(an) * r * f, cy + math.sin(an) * r * f
            for s in (-1, 1):
                b = an + s * 0.7
                d.line([P(mx), P(my), P(mx + math.cos(b) * r * 0.25), P(my + math.sin(b) * r * 0.25)], fill=ICE + (a,), width=I(max(2, r / 12)))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        abyss(img, t, (14, 80, 80))
        put_urano(img, 540, 820, 290 + 20 * eo(clamp(u / 3)), t * 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        astronaut(img, 250 + 30 * math.sin(t * 1.2), 1180 - 18 * math.sin(t * 1.7), 0.42, rot=-18 + 6 * math.sin(t), arms=0.8, legs=0.4)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, MINT, stroke=8)
        pill(img, 540, 440, "PARTE 1 · URANO", 46, t, 0.2, face=AMBER)
        stamp(img, "¡GIRA ACOSTADO!", 540, 1250, t, en(0) - 0.8, size=80, face=CORAL)
    elif i == 1:
        abyss(img, t, (10, 50, 70), seed=2)
        glow(d, 150, 560, 40, AMBER, 220); d.ellipse([P(150 - 18), P(560 - 18), P(150 + 18), P(560 + 18)], fill=(255, 245, 210, 255))
        text(d, (150, 640), "SOL", 44, AMBER)
        put_urano(img, 790, 860, 190, t * 0.35, rings=True)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.2) / 2.6))
        light_pulse(img, 170, 575, 690, 830, k)
        mins = int(160 * k)
        timechip(img, f"{mins // 60} h {mins % 60:02d} min", t, st(1) + 0.1, y=1200, col=AMBER)
        pill(img, 540, 400, "2,900 MILLONES DE KM", 50, t, st(1) + 0.3, face=MINT)
    elif i == 2:
        abyss(img, t, (30, 30, 90), seed=3)
        put_sphere(img, 290, 830, 140, t * 0.6, "earth")
        put_urano(img, 770, 830, 175, t * 0.6, rings=False)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.3) / 1.6))
        axis(d, 290, 830, 210, 23.4, WHITE)
        axis(d, 770, 830, 250, 23.4 + (97.8 - 23.4) * k, AMBER, 8)
        text(d, (290, 1110), "TIERRA 23°", 56, WHITE)
        text(d, (770, 1110), f"URANO {int(23 + 75 * k)}°", 56, AMBER)
        pill(img, 540, 400, "UN POLO MIRA AL SOL", 50, t, st(2) + 0.4, face=MINT)
        stamp(img, "¡VA DE LADO!", 540, 1250, t, st(2) + 2.3, size=88, face=CORAL)
    elif i == 3:
        abyss(img, t, (10, 90, 80), seed=4)
        wind_streaks(d, t, 34, MINT, 1800, a=150)
        wind_streaks(d, t, 16, WHITE, 2600, a=120, seed=7)
        sh = 1 + 0.02 * math.sin(t * 45)
        ax = 540 + 260 * eo(clamp(u / 2.6)) + 6 * math.sin(t * 40)
        astronaut(img, ax, 860 + 10 * math.sin(t * 9), 0.7 * sh, rot=60 + 30 * u + 8 * math.sin(t * 30), arms=1.0, legs=0.9)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} km/h", 540, 420, t, st(3) + 0.2, 2.0, 110, MINT, 900)
        stamp(img, "¡3 VECES UN HURACÁN!", 540, 1250, t, st(3) + 2.0, size=72, face=CORAL)
    elif i == 4:
        abyss(img, t, (20, 60, 110), seed=5)
        k = eo(clamp((u - 0.2) / 3.0))
        img.alpha_composite(Image.new("RGBA", img.size, (120, 200, 255, int(50 * k))))
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(7):
            frost(d, 120 + j * 140, 300 + (j % 2) * 60 + ((t * 40 + j * 90) % 1000), 26 + (j % 3) * 10, 200)
        thermo(d, 250, 830, 1 - k * 0.92, f"{int(15 - 239 * k)} °C", ICE)
        astronaut(img, 870, 900, 0.6, rot=0, arms=0.15, legs=0.1, suitc=(int(236 - 60 * k), int(238 - 10 * k), 255))
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(5):
            frost(d, 790 + (j % 3) * 70, 800 + j * 50, 18 + 12 * k, int(230 * k))
        pill(img, 540, 400, "49 GRADOS SOBRE EL CERO ABSOLUTO", 40, t, st(4) + 0.3, face=MINT)
        stamp(img, "LA MÁS FRÍA", 540, 1250, t, st(4) + 3.4, size=90, face=CORAL)
    elif i == 5:
        k = eo(clamp(u / 3.2))
        abyss(img, t, (6, 30, 40), seed=6, dark=0.35 * k)
        ice_ground(img, 1130, t, lit=1 - 0.7 * k)
        d = ImageDraw.Draw(img, "RGBA")
        sy = 1060 + 260 * k
        glow(d, 820, sy, 50, AMBER, int(200 * (1 - k)))
        d.ellipse([P(820 - 28), P(sy - 28), P(820 + 28), P(sy + 28)], fill=(255, 236, 180, int(255 * (1 - k))))
        ice_ground(img, 1130, t, lit=1 - 0.7 * k)
        d = ImageDraw.Draw(img, "RGBA")
        bx, by = 330, 1000
        if k > 0.5:
            d.polygon([(P(bx + 40), P(by - 30)), (P(bx + 520), P(by - 180)), (P(bx + 520), P(by + 60))], fill=(255, 240, 190, int(60 * (k - 0.5) * 2)))
        astronaut(img, bx, by, 0.55, rot=0, arms=0.5, legs=0.1)
        d = ImageDraw.Draw(img, "RGBA")
        yrs = 1 + int(41 * eo(clamp((u - 0.6) / 2.6)))
        text(d, (540, 560), f"AÑO {yrs}", 130, PALE, stroke=8)
        text(d, (540, 690), "DE NOCHE", 70, MINT)
        stamp(img, "42 AÑOS SIN SOL", 540, 1260, t, st(5) + 3.2, size=84, face=CORAL)
    elif i == 6:
        abyss(img, t, (14, 70, 80), seed=7)
        put_urano(img, 540, 1060, 180, t * 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        # frío (izquierda) vs viento (derecha)
        frost(d, 230, 740, 90 + 6 * math.sin(t * 3), 255)
        for k in range(4):
            r = 50 + k * 26; an = math.degrees(t * 4) + k * 40
            d.arc([P(850 - r), P(740 - r), P(850 + r), P(740 + r)], an, an + 220, fill=MINT + (230,), width=I(8))
        text(d, (230, 880), "FRÍO", 64, ICE)
        text(d, (850, 880), "VIENTO", 64, MINT)
        pill(img, 540, 400, "¿QUÉ TE VENCE PRIMERO?", 56, t, st(6) + 0.2, face=AMBER)
        pill(img, 540, 540, "DIME UNA PALABRA", 46, t, st(6) + 1.0, face=MINT)
        if t > en(6) - 1.5: pill(img, 540, 1270, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.8, st(2) + 2.3, st(3) + 2.0, st(4) + 3.4, st(5) + 3.2]
