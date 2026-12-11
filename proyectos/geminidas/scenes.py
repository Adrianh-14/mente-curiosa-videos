# GEMÍNIDAS — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: medianoche violeta/ciruela + meteoros dorados (las Gemínidas son amarillas) + acento menta y fucsia
# (distinta del atardecer melocotón/turquesa de "sin océanos" y del cobalto/magenta de Neptuno)
GOLD = (255, 206, 90); GOLD2 = (255, 160, 60); MINT = (110, 240, 200); PINK = (255, 70, 140)
PLUM = (60, 20, 70); NIGHT = (10, 6, 26); ICEB = (140, 210, 255); ROCK = (120, 104, 98); SEPIA = (210, 170, 110)

_NB = {}
def night_bg(img, t, sepia=0.0, glow_hz=1.0):
    key = (round(sepia, 2), round(glow_hz, 2))
    if key not in _NB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([6, 4, 20.0]); mid = np.array([34, 14, 58.0]); bot = np.array([120, 40, 90.0])
        f = np.clip(y / 0.7, 0, 1)
        arr = top * (1 - f ** 1.4)[..., None] + mid * (f ** 1.4)[..., None]
        hz = np.clip((y - 0.55) / 0.2, 0, 1) ** 1.3 * glow_hz
        arr = arr * (1 - hz)[..., None] + bot * hz[..., None]
        # vía láctea diagonal
        band = np.exp(-((y - 0.45 + 0.35 * x) / 0.09) ** 2) * (y < 0.68)
        r = np.random.RandomState(11); n = r.rand(h // 4, w // 4)
        n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        arr = arr + (band * (0.5 + 0.6 * n))[..., None] * np.array([70, 50, 110.0])
        if sepia > 0:
            g = arr.mean(axis=2, keepdims=True)
            sep = g * np.array([1.25, 1.0, 0.72]) + np.array([20, 12, 0.0])
            arr = arr * (1 - sepia) + sep * sepia
        stl = np.zeros((h, w))
        for k in range(320):
            sx, sy = int(r.rand() * w), int(r.rand() * h * 0.72); stl[sy, sx] = 0.35 + 0.65 * r.rand()
        _NB[key] = (arr, stl)
    arr, stl = _NB[key]
    h, w = arr.shape[:2]
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    tw = 0.55 + 0.45 * np.sin(t * 3.3 + x * 53 + y * 91)
    out = arr + (stl * tw)[..., None] * np.array([255, 240, 225.0])
    im = Image.fromarray(np.clip(out, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(im, (0, 0))

def hills(img, base=1230, col=(14, 8, 22), palms=True, seed=2):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    pts = [(P(x), P(base - 60 * math.sin(x / 260 + seed) ** 2 - 24 * math.sin(x / 70 + seed))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts + [(P(W), P(H))], fill=(34, 16, 44, 255))
    pts2 = [(P(x), P(base + 70 - 30 * math.sin(x / 180 + seed * 2))) for x in range(0, W + 20, 20)]
    d.polygon([(0, P(H))] + pts2 + [(P(W), P(H))], fill=col + (255,))
    if palms:
        for px, s, lean in ((120, 1.0, 0.25), (990, 0.85, -0.3), (210, 0.7, 0.4)):
            palm(d, px, base + 90, s, lean, col)
    img.alpha_composite(lay)

def palm(d, x, y, s, lean, col):
    tx, ty = x + 120 * lean * s, y - 300 * s
    pts = [(P(x + (tx - x) * k / 10 + 12 * s * math.sin(k / 3)), P(y + (ty - y) * k / 10)) for k in range(11)]
    d.line(pts, fill=col + (255,), width=I(16 * s))
    for k in range(7):
        a = -math.pi + k * math.pi / 6 + 0.2
        ex, ey = tx + math.cos(a) * 140 * s, ty + math.sin(a) * 60 * s + 50 * s
        mx, my = tx + math.cos(a) * 70 * s, ty + math.sin(a) * 60 * s - 10 * s
        d.line([P(tx), P(ty), P(mx), P(my), P(ex), P(ey)], fill=col + (255,), width=I(12 * s), joint="curve")

def streak(d, hx, hy, ang, ln, a, col=GOLD, wd=7):
    """meteoro: cabeza brillante y estela que se desvanece (en una capa)"""
    dx, dy = -math.cos(ang), -math.sin(ang)
    n = 12
    for k in range(n, 0, -1):
        f0, f1 = (k - 1) / n, k / n
        aa = int(a * (1 - f1) ** 1.3)
        if aa <= 2: continue
        d.line([P(hx + dx * ln * f0), P(hy + dy * ln * f0), P(hx + dx * ln * f1), P(hy + dy * ln * f1)],
               fill=col + (aa,), width=max(1, I(wd * (1 - f0 * 0.8))))
    d.ellipse([P(hx - wd * 0.9), P(hy - wd * 0.9), P(hx + wd * 0.9), P(hy + wd * 0.9)], fill=(255, 250, 225, int(a)))

def shower(img, t, n=14, rad=(800, 260), seed=5, life=0.7, period=1.6, col=GOLD, lmax=420, y_max=1200, wd=6):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(seed)
    for k in range(n):
        ang = math.radians(100 + r.rand() * 120)   # hacia abajo-izquierda desde el radiante
        d0 = 80 + r.rand() * 380; spd = 900 + r.rand() * 700
        off = r.rand() * period; per = period * (0.7 + 0.6 * r.rand())
        ph = (t + off) % per
        if ph > life: continue
        q = ph / life
        dist = d0 + spd * ph
        hx, hy = rad[0] + math.cos(ang) * dist, rad[1] + math.sin(ang) * dist
        if hy > y_max or hy < 240: continue
        a = 255 * math.sin(math.pi * q) ** 0.6
        streak(d, hx, hy, ang, min(lmax, 60 + 900 * ph), a, col, wd * (0.6 + 0.6 * r.rand()))
    img.alpha_composite(lay)

def watcher(img, x, y, s, t):
    """persona en silueta sentada mirando al cielo"""
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); c = (8, 4, 14, 255)
    d.ellipse([P(x - 28 * s), P(y - 190 * s), P(x + 28 * s), P(y - 134 * s)], fill=c)
    d.polygon([(P(x - 40 * s), P(y - 130 * s)), (P(x + 34 * s), P(y - 130 * s)), (P(x + 50 * s), P(y)), (P(x - 50 * s), P(y))], fill=c)
    d.line([P(x + 30 * s), P(y - 110 * s), P(x + 90 * s), P(y - 190 * s)], fill=c, width=I(16 * s))  # brazo señalando
    d.polygon([(P(x - 50 * s), P(y)), (P(x + 110 * s), P(y - 10 * s)), (P(x + 120 * s), P(y + 14 * s)), (P(x - 50 * s), P(y + 16 * s))], fill=c)
    img.alpha_composite(lay)

def asteroid(d, x, y, r, rot=0.0, heat=0.0):
    pts = []
    for k in range(18):
        a = k / 18 * 6.283 + rot
        rr = r * (1 + 0.14 * math.sin(k * 2.3) + 0.08 * math.cos(k * 4.1))
        pts.append((P(x + math.cos(a) * rr), P(y + math.sin(a) * rr * 0.82)))
    base = tuple(int(ROOK * (1 - heat) + HC * heat) for ROOK, HC in zip(ROCK, (255, 120, 50)))
    d.polygon(pts, fill=base + (255,), outline=(60, 50, 50, 255))
    for k, (cx, cy, cr) in enumerate(((-0.3, -0.2, 0.22), (0.35, 0.1, 0.16), (-0.05, 0.35, 0.12), (0.2, -0.38, 0.1))):
        ca, sa = math.cos(rot), math.sin(rot)
        px, py = x + (cx * ca - cy * sa) * r, y + (cx * sa + cy * ca) * r * 0.82
        shade = tuple(int(c * 0.7) for c in base)
        d.ellipse([P(px - cr * r), P(py - cr * r * 0.8), P(px + cr * r), P(py + cr * r * 0.8)], fill=shade + (255,))
    d.chord([P(x - r), P(y - r * 0.82), P(x + r), P(y + r * 0.82)], 200, 330, fill=tuple(min(255, int(c * 1.2)) for c in base) + (90,))

def comet(img, x, y, s, t):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    for k in range(10, 0, -1):
        w_ = 40 * s * k / 10
        d.polygon([(P(x), P(y - w_ * 0.4)), (P(x - 330 * s * k / 10 - 10 * math.sin(t * 3 + k)), P(y - 90 * s * k / 10 - w_)), (P(x - 330 * s * k / 10), P(y - 90 * s * k / 10 + w_)), (P(x), P(y + w_ * 0.4))], fill=ICEB + (int(26 + 6 * k),))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, x, y, 34 * s, (200, 240, 255), 170)
    d.ellipse([P(x - 22 * s), P(y - 22 * s), P(x + 22 * s), P(y + 22 * s)], fill=(235, 250, 255, 255))

def tally(d, n, x0, y0, col=INK):
    for k in range(n):
        g, j = divmod(k, 5)
        gx = x0 + (g % 4) * 190; gy = y0 + (g // 4) * 150
        if j < 4: d.line([P(gx + j * 32), P(gy), P(gx + j * 32 + 6), P(gy + 100)], fill=col + (255,), width=I(10))
        else: d.line([P(gx - 18), P(gy + 70), P(gx + 128), P(gy + 20)], fill=PINK + (255,), width=I(10))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        night_bg(img, t)
        shower(img, t, 34, (820, 300), seed=3, period=1.0, life=0.8, lmax=520, wd=9)
        hills(img, 1230)
        watcher(img, 560, 1300, 1.0, t)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 820, 300, 26, GOLD, 120)
        text(d, (540, 300), "5 DATOS DE LAS GEMÍNIDAS", 64, GOLD, stroke=8)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.2, face=MINT, fg=INK)
        if t > en(0) - 1.0: stamp(img, "¡ESTE FIN DE SEMANA!", 540, 720, t, en(0) - 1.0, size=70, rot=-5, face=PINK)
    elif i == 1:
        night_bg(img, t, glow_hz=0.4)
        d = ImageDraw.Draw(img, "RGBA")
        # izquierda: cometa tachado
        comet(img, 330, 700, 1.4, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (270, 900), "COMETA", 50, ICEB, stroke=6)
        if u > 1.0:
            cl = layer(); dc = ImageDraw.Draw(cl, "RGBA")
            dc.line([P(110), P(560), P(450), P(860)], fill=PINK + (255,), width=I(16)); dc.line([P(450), P(560), P(110), P(860)], fill=PINK + (255,), width=I(16))
            place(img, cl, 280, 710, 1.0, 0, clamp((u - 1.0) / 0.3)); d = ImageDraw.Draw(img, "RGBA")
        # derecha: asteroide Faetón con estela de piedritas doradas
        g = back((u - 1.6) / 0.5)
        if g > 0.01:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            r = np.random.RandomState(4)
            for k in range(40):
                f = r.rand(); px = 790 - 360 * f + 20 * math.sin(k); py = 1080 + 180 * f + 40 * (r.rand() - 0.5)
                rr = 3 + 5 * r.rand()
                dl.ellipse([P(px - rr), P(py - rr), P(px + rr), P(py + rr)], fill=GOLD + (int(230 * (1 - f * 0.7)),))
            glow(dl, 800, 1060, 120, GOLD2, 60)
            asteroid(dl, 800, 1060, 125, t * 0.4)
            place(img, lay, 800, 1060, g)
            d = ImageDraw.Draw(img, "RGBA")
            if u > 2.0: pill(img, 800, 1270, "ASTEROIDE FAETÓN", 44, t, st(1) + 2.0, face=GOLD, fg=INK)
        num_badge(img, 1, t, st(1) - 0.1)
        if u > en(1) - st(1) - 1.1: stamp(img, "¡UNA ROCA!", 300, 1100, t, en(1) - 1.1, size=72, rot=-6, face=PINK)
    elif i == 2:
        night_bg(img, t, glow_hz=0.2)
        d = ImageDraw.Draw(img, "RGBA")
        sx, sy = 360, 860
        glow(d, sx, sy, 170, (255, 180, 60), 150)
        d.ellipse([P(sx - 120), P(sy - 120), P(sx + 120), P(sy + 120)], fill=(255, 210, 90, 255))
        d.ellipse([P(sx - 90), P(sy - 90), P(sx + 90), P(sy + 90)], fill=(255, 240, 170, 255))
        # órbita de Mercurio (círculo) y de Faetón (elipse muy alargada que pasa por dentro)
        mr = 225
        d.ellipse([P(sx - mr), P(sy - mr), P(sx + mr), P(sy + mr)], outline=(170, 170, 200, 255), width=I(4))
        ma = t * 0.9
        mx, my = sx + math.cos(ma) * mr, sy + math.sin(ma) * mr
        d.ellipse([P(mx - 20), P(my - 20), P(mx + 20), P(my + 20)], fill=(170, 160, 150, 255))
        text(d, (sx + 60, sy - mr - 40), "MERCURIO", 34, (200, 200, 220), stroke=5)
        # elipse de Faetón: perihelio a 120 px del Sol, afelio fuera de pantalla
        peri, a_ = 160, 620
        cx_ = sx + a_ - peri; bb = 230
        pts = [(P(cx_ + a_ * math.cos(v)), P(sy + bb * math.sin(v))) for v in np.linspace(0, 6.283, 90)]
        d.line(pts, fill=GOLD + (255,), width=I(4))
        k = eo(clamp((u - 0.2) / 2.4))
        v = math.pi * (0.25 + 0.75 * k)   # baja por la órbita hasta el perihelio
        fx, fy = cx_ + a_ * math.cos(v), sy - bb * math.sin(v)
        heat = clamp((k - 0.5) / 0.5)
        if heat > 0: glow(d, fx, fy, 60, (255, 90, 30), int(200 * heat))
        asteroid(d, fx, fy, 44, t, heat)
        thermo(d, 840, 1050, 0.15 + 0.8 * k, "", (255, 90, 40))
        counter(d, lambda vv: f"+{int(vv)} °C", 840, 700, t, st(2) + 0.3, 2.4, 92, GOLD, 700)
        num_badge(img, 2, t, st(2) - 0.1)
        if u > en(2) - st(2) - 1.1: stamp(img, "¡AL ROJO VIVO!", 540, 1280, t, en(2) - 1.1, size=72, rot=4, face=PINK)
    elif i == 3:
        night_bg(img, t, glow_hz=0.6)
        d = ImageDraw.Draw(img, "RGBA")
        sl = layer(); speedlines(ImageDraw.Draw(sl, "RGBA"), t, 22, col=(255, 220, 150), dirx=-1, a=90); img.alpha_composite(sl)
        # un meteoro gigante que cruza la pantalla en diagonal
        k = clamp(u / 4.0)
        hx, hy = 1080 - 980 * k, 960 + 240 * k
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        streak(dl, hx, hy, math.atan2(240, -980), 700, 255, GOLD, 26)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, hx, hy, 60, (255, 240, 200), 200)
        counter(d, lambda vv: f"{int(vv)} KM", 540, 600, t, st(3) + 0.2, 1.6, 150, GOLD, 35)
        if u > 1.4: timechip(img, "EN 1 SEGUNDO", t, st(3) + 1.4, y=770, col=MINT)
        if u > 2.3: pill(img, 540, 1300, "≈ 126,000 KM/H", 56, t, st(3) + 2.3, face=MINT, fg=INK)
        num_badge(img, 3, t, st(3) - 0.1)
    elif i == 4:
        night_bg(img, t, sepia=0.85)
        shower(img, t, 3, (820, 300), seed=8, period=3.0, col=SEPIA, lmax=260, wd=4)
        d = ImageDraw.Draw(img, "RGBA")
        # libreta antigua con rayitas
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rounded_rectangle([P(150), P(560), P(930), P(1180)], P(20), fill=(242, 226, 190, 255), outline=(120, 90, 50, 255), width=I(6))
        for k in range(7): dl.line([P(180), P(650 + k * 75), P(900), P(650 + k * 75)], fill=(190, 160, 120, 255), width=I(2))
        dl.text((P(540), P(610)), "Diciembre, 1800s", font=F(BLACK, 40), fill=(120, 80, 40, 255), anchor="mm")
        n = int(clamp((u - 0.3) / 2.6) * 20)
        tally(dl, n, 230, 680, (60, 40, 30))
        place(img, lay, 540, 870, back((u + 0.05) / 0.4), -3)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 1.0: pill(img, 540, 1270, f"{n} POR HORA", 64, t, st(4) + 1.0, face=SEPIA, fg=INK)
        num_badge(img, 4, t, st(4) - 0.1)
    elif i == 5:
        night_bg(img, t)
        dens = clamp((u - 0.2) / 1.6)
        shower(img, t, 8 + int(40 * dens), (820, 300), seed=21, period=1.0, lmax=420, wd=6)
        hills(img, 1260, seed=4)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 820, 300, 40, GOLD, 160)
        counter(d, lambda vv: f"{int(20 + vv)} / HORA", 540, 620, t, st(5) + 0.2, 1.6, 110, GOLD, 130)
        if u > 2.0: calcard(img, 540, 900, "DICIEMBRE", "13 → 14", t, st(5) + 2.0)
        num_badge(img, 5, t, st(5) - 0.1)
        if u > en(5) - st(5) - 1.0: stamp(img, "¡2 POR MINUTO!", 540, 1150, t, en(5) - 1.0, size=70, rot=-4, face=PINK)
    elif i == 6:
        night_bg(img, t)
        shower(img, t, 16, (820, 300), seed=33, period=1.4, lmax=420, wd=6, y_max=1150)
        hills(img, 1240, seed=6)
        watcher(img, 300, 1320, 1.0, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿CUÁNTAS VAS A", 84, GOLD, stroke=9)
        text(d, (540, 420), "CONTAR EN 1 HORA?", 80, WHITE, stroke=9)
        # contador de mano
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rounded_rectangle([P(620), P(700), P(920), P(960)], P(40), fill=(40, 40, 60, 255), outline=MINT + (255,), width=I(6))
        dl.rounded_rectangle([P(660), P(760), P(880), P(880)], P(14), fill=(10, 12, 20, 255))
        cnt = int((t - st(6)) * 4.5)
        dl.text((P(770), P(822)), f"{cnt:03d}", font=F(BLACK, 90), fill=MINT + (255,), anchor="mm")
        dl.ellipse([P(745), P(650), P(795), P(705)], fill=PINK + (255,))
        img.alpha_composite(lay)
        if t < en(6) - 1.5: pill(img, 540, 1080, "DIME EL NÚMERO", 60, t, st(6) + 0.8, face=MINT, fg=INK)
        else: pill(img, 540, 1080, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=PINK, fg=WHITE)

IMPACT_LIST = [en(0) - 1.0, st(1) + 1.0, en(1) - 1.1, en(2) - 1.1, st(3) + 1.4, st(5) + 2.0, en(5) - 1.0]
