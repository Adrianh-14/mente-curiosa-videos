# ÍO, LA LUNA VOLCÁNICA (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Look: cielo violeta-negro (no azul), Júpiter gigante, suelo de azufre amarillo con manchas
# naranjas y negras, acentos amarillo ácido + magenta. Distinto a Kola (roca ocre / cielo ártico).
SULF = (236, 214, 70); ACID = (214, 255, 60); MAG = (255, 70, 200); LAVA = (255, 110, 30)
FROST = (170, 230, 255); VIO = (150, 90, 255)
_IOBG = {}

def io_sky(img):
    if "sky" not in _IOBG:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None]; x = np.linspace(-1, 1, Wp)[None, :]
        top = np.array([6, 2, 14.0]); mid = np.array([40, 12, 60.0])
        f = np.clip(y / 0.8, 0, 1)
        arr = top * (1 - f)[..., None] + mid * f[..., None] + 0 * x[..., None]
        g = np.exp(-((x + 0.5) ** 2 + (y - 0.3) ** 2 * 4) / 0.3)[..., None]
        arr = arr + g * np.array([60, 10, 50.0])
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        d = ImageDraw.Draw(im); r = np.random.RandomState(77)
        for k in range(260):
            sx, sy = r.rand() * Wp, r.rand() * Hp * 0.7; m = r.rand() ** 4; rad = 1.2 + 4 * m
            d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=[(255, 255, 255), (255, 220, 250), (220, 210, 255)][k % 3] + (int(100 + 150 * r.rand()),))
        _IOBG["sky"] = im
    img.paste(_IOBG["sky"], (0, 0))

def io_ground(img, t, gy=1050, wob=0.0, frost=0.0):
    """suelo de azufre desde gy hasta el final; wob = desplazamiento vertical (marea)"""
    d = ImageDraw.Draw(img, "RGBA")
    def hy(x): return gy - wob - 28 * math.sin(x / 170 + 0.6) - 14 * math.sin(x / 61 + 2.0)
    pts = [(P(x), P(hy(x))) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(P(W + 40), P(H)), (P(-20), P(H))], fill=(205, 176, 52, 255))
    for k in range(6):
        yy = gy - wob + 40 + k * 70
        c = [(222, 196, 66), (196, 150, 46), (230, 210, 90), (180, 120, 40), (214, 186, 60), (170, 110, 36)][k]
        d.polygon([(P(x), P(yy + 16 * math.sin(x / 140 + k))) for x in range(-20, W + 40, 30)] + [(P(W + 40), P(H)), (P(-20), P(H))], fill=c + (255,))
    r = np.random.RandomState(4)
    for k in range(26):
        x = r.rand() * W; y = gy - wob + 30 + r.rand() * 420; rx = 20 + 70 * r.rand(); ry = rx * 0.28
        col = [(30, 20, 18), (200, 80, 30), (250, 240, 200), (120, 60, 30)][k % 4]
        d.ellipse([P(x - rx), P(y - ry), P(x + rx), P(y + ry)], fill=col + (255,))
    d.line(pts, fill=(255, 245, 150, 255), width=I(5))
    if frost > 0:
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.polygon(pts + [(P(W + 40), P(H)), (P(-20), P(H))], fill=(200, 235, 255, int(185 * frost)))
        r2 = np.random.RandomState(12)
        for k in range(60):
            x = r2.rand() * W; y = gy - wob + 20 + r2.rand() * 440; rr = 3 + 5 * r2.rand()
            dl.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(255, 255, 255, 255))
        img.alpha_composite(lay)
    if "shade" not in _IOBG:
        y = np.linspace(0, 1, H * K)[:, None]
        a = np.clip((y * H - 1330) / 160, 0, 1) * 170 + 0 * np.zeros((1, W * K))
        sh = np.zeros((H * K, W * K, 4), "uint8"); sh[..., 3] = a.astype("uint8"); sh[..., 0] = 20; sh[..., 2] = 30
        _IOBG["shade"] = Image.fromarray(sh, "RGBA")
    img.alpha_composite(_IOBG["shade"])
    return hy

def jupiter(img, x, y, R, t):
    R = int(round(R / 6.0) * 6)
    if len(_GRID) > 6: _GRID.clear()
    if len(_HALO) > 6: _HALO.clear()
    put_sphere(img, x, y, R, t * 0.05, kind="jupiter", light=(-0.7, -0.2, 0.68), atmo=(255, 190, 120))

def plume(img, x, by, h, t, k=1.0, col=SULF, seed=1):
    """columna volcánica en forma de paraguas (como las de Ío)"""
    if k <= 0.01: return
    lay = layer(); dl = ImageDraw.Draw(lay)
    hh = h * k; top = by - hh
    for j in range(40):
        f = j / 39; yy = by - hh * f; ww = 16 + 30 * f
        dl.ellipse([P(x - ww), P(yy - ww * 0.6), P(x + ww), P(yy + ww * 0.6)], fill=col + (90,))
    cw = 30 + hh * 0.55
    dl.chord([P(x - cw), P(top - cw * 0.35), P(x + cw), P(top + cw * 0.45)], 180, 360, fill=col + (110,))
    r = np.random.RandomState(seed)
    for n in range(34):
        a = r.rand() * math.pi; ph = (t * 0.5 + r.rand()) % 1.0
        px = x + math.cos(a) * cw * ph; py = top + cw * 0.05 - math.sin(a) * cw * 0.32 * (1 - (ph - 0.5) ** 2 * 2) + ph * hh * 0.35
        dl.ellipse([P(px - 5), P(py - 5), P(px + 5), P(py + 5)], fill=(255, 250, 200, int(220 * (1 - ph))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(7))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(2))))
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, x, by, 40, LAVA, 200, 6)
    d.polygon([(P(x - 80), P(by + 20)), (P(x - 22), P(by - 18)), (P(x + 22), P(by - 18)), (P(x + 80), P(by + 20))], fill=(60, 34, 24, 255))
    d.ellipse([P(x - 24), P(by - 26), P(x + 24), P(by - 10)], fill=(255, 150, 50, 255))

def lava_river(img, t, x0, x1, y):
    d = ImageDraw.Draw(img, "RGBA")
    pts_t = [(P(x), P(y - 34 + 10 * math.sin(x / 50 + t * 2))) for x in range(int(x0), int(x1) + 1, 15)]
    pts_b = [(P(x), P(y + 34 + 10 * math.sin(x / 47 + t * 2 + 1))) for x in range(int(x1), int(x0) - 1, -15)]
    glow(d, (x0 + x1) / 2, y, (x1 - x0) / 2.2, LAVA, 120, 6)
    d.polygon(pts_t + pts_b, fill=(255, 90, 20, 255))
    for k in range(10):
        xx = x0 + ((k * 53 + t * 80) % (x1 - x0)); d.ellipse([P(xx - 14), P(y - 6), P(xx + 14), P(y + 6)], fill=(255, 230, 120, 255))

def ftext(img, xy, s, size, col=WHITE, a=255, stroke=6):
    if a <= 3: return
    lay = layer(); text(ImageDraw.Draw(lay), xy, s, size, col, 255, stroke=stroke)
    if a < 255: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a / 255)))
    img.alpha_composite(lay)

def walker(img, x, y, s, t, rot=0, arms=0.5):
    astronaut(img, x, y, s, rot=rot, arms=arms, legs=0.4 + 0.15 * math.sin(t * 3), suitc=(236, 238, 244), t=t)

def SCENE(i, img, t, q):
    u = t - st(i); d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        io_sky(img)
        jupiter(img, 760, 640, 330, t)
        io_ground(img, t, 1080)
        plume(img, 230, 1090, 520, t, 0.75 + 0.25 * eo(clamp(t / 1.5)), seed=3)
        land = eo(clamp(t / 2.6))
        walker(img, 640, 560 + 400 * land, 0.5, t, arms=0.9 - 0.4 * land)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 540, 420, "ÍO · LUNA DE JÚPITER", 48, t, 0.3, face=ACID)
        if t > en(0) - 0.8: stamp(img, "¡ATERRIZAS!", 540, 1250, t, en(0) - 0.8, size=80, face=MAG, rot=-5)
    elif i == 1:
        io_sky(img)
        g = eo(clamp(u / 2.4))
        jupiter(img, 600, 720, 250 + 260 * g, t)
        io_ground(img, t, 1180)
        walker(img, 300, 1110, 0.42, t, arms=0.2)
        # Luna de comparación
        a = clamp((u - 1.0) / 0.5)
        if a > 0:
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([P(150 - 16), P(380 - 16), P(150 + 16), P(380 + 16)], fill=(235, 235, 225, int(255 * a)))
            ftext(img, (150, 440), "LUNA", 36, WHITE, 255 * a, stroke=5)
        counter(ImageDraw.Draw(img, "RGBA"), lambda v: f"×{int(v)}", 600, 720, t, st(1) + 1.2, 1.8, 170, YEL, 35)
        if u > 3.2: pill(img, 600, 920, "MÁS ANCHO QUE LA LUNA", 46, t, st(1) + 3.2, face=ACID)
    elif i == 2:
        io_sky(img)
        jupiter(img, 900, 330, 150, t)
        io_ground(img, t, 1180)
        for n, (x, h, dl) in enumerate(((180, 640, 0.0), (520, 820, 0.5), (860, 560, 1.0), (360, 380, 1.5), (720, 420, 1.8))):
            plume(img, x, 1190 + (n % 2) * 40, h, t, eo(clamp((u - dl) / 1.0)), col=[SULF, (255, 210, 110), (250, 240, 170), SULF, (255, 190, 90)][n], seed=n + 5)
        counter(ImageDraw.Draw(img, "RGBA"), lambda v: f"{int(v)} VOLCANES", 540, 300, t, st(2) + 0.2, 2.2, 78, ACID, 400)
        if u > 2.8:
            d = ImageDraw.Draw(img, "RGBA")
            d.line([P(1010), P(1180), P(1010), P(360)], fill=MAG + (255,), width=I(6))
            for yy in (360, 1180): d.line([P(990), P(yy), P(1030), P(yy)], fill=MAG + (255,), width=I(6))
            stamp(img, "500 KM DE ALTO", 540, 450, t, st(2) + 2.8, size=66, face=MAG, rot=4)
    elif i == 3:
        io_sky(img)
        jupiter(img, 540, 560, 230, t)
        wob = 70 * math.sin(u * 2.2)
        hy = io_ground(img, t, 1080, wob=wob)
        walker(img, 540, hy(540) - 70, 0.5, t, rot=6 * math.sin(u * 2.2), arms=0.85)
        d = ImageDraw.Draw(img, "RGBA")
        # regla de marea
        x = 900; yb = 1080
        d.line([P(x), P(yb - 100), P(x), P(yb + 60)], fill=ACID + (255,), width=I(8))
        d.polygon([(P(x - 22), P(yb - 100)), (P(x + 22), P(yb - 100)), (P(x), P(yb - 135))], fill=ACID + (255,))
        d.polygon([(P(x - 22), P(yb + 60)), (P(x + 22), P(yb + 60)), (P(x), P(yb + 95))], fill=ACID + (255,))
        pill(img, 820, 880, "↕ 100 m", 56, t, st(3) + 0.6, face=ACID)
        if u > 2.8: stamp(img, "¡EL SUELO SE MUEVE!", 540, 340, t, st(3) + 2.8, size=60, face=MAG, rot=-4)
    elif i == 4:
        io_sky(img)
        jupiter(img, 540, 430, 160, t)
        io_ground(img, t, 900)
        lay = layer(); io_ground(lay, t, 900, frost=1.0)
        cut = Image.new("L", lay.size, 0); ImageDraw.Draw(cut).rectangle([P(540), 0, P(W), P(H)], fill=255)
        img.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", lay.size, 0), cut))
        img.alpha_composite(_IOBG["shade"])
        lava_river(img, t, 0, 470, 1080)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(540), P(860), P(540), P(1360)], fill=(255, 255, 255, 120), width=I(4))
        walker(img, 540, 1000, 0.45, t, arms=0.7)
        d = ImageDraw.Draw(img, "RGBA")
        hot = eo(clamp((u - 0.2) / 1.4)); cold = eo(clamp((u - 2.0) / 1.4))
        thermo(d, 130, 1010, 0.2 + 0.75 * hot, "", RED)
        thermo(d, 950, 1010, 0.85 - 0.75 * cold, "", CYAN)
        counter(ImageDraw.Draw(img, "RGBA"), lambda v: f"{int(v):,} °C", 300, 560, t, st(4) + 0.2, 1.4, 70, ORANGE, 1600)
        counter(ImageDraw.Draw(img, "RGBA"), lambda v: f"-{int(v)} °C", 780, 560, t, st(4) + 2.0, 1.4, 70, FROST, 130)
    elif i == 5:
        io_sky(img)
        jupiter(img, 820, 470, 260, t)
        io_ground(img, t, 1150)
        lay = layer(); dl = ImageDraw.Draw(lay)
        r = np.random.RandomState(9)
        for n in range(70):
            ph = (t * 0.9 + r.rand()) % 1.0
            x0, y0 = 820 + (r.rand() - 0.5) * 300, 470 + (r.rand() - 0.5) * 300
            x1, y1 = 360 + (r.rand() - 0.5) * 120, 1000 + (r.rand() - 0.5) * 120
            px, py = x0 + (x1 - x0) * ph, y0 + (y1 - y0) * ph
            dl.line([P(px), P(py), P(px + (x1 - x0) * 0.05), P(py + (y1 - y0) * 0.05)], fill=MAG + (220,), width=I(5))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(3)))); img.alpha_composite(lay)
        walker(img, 360, 1080, 0.5, t, arms=0.9)
        red = clamp((u - 1.0) / 3.0)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 360, 1000, 110, MAG, int(150 * red), 6)
        # barra de dosis
        x0, x1, yb = 140, 940, 330
        f = eo(clamp((u - 0.4) / 2.8))
        d.rounded_rectangle([P(x0), P(yb - 30), P(x1), P(yb + 30)], P(30), fill=(0, 0, 0, 180), outline=WHITE + (200,), width=I(4))
        d.rounded_rectangle([P(x0 + 6), P(yb - 24), P(x0 + 6 + (x1 - x0 - 12) * f), P(yb + 24)], P(24), fill=MAG + (255,))
        xm = x0 + (x1 - x0) / 5
        d.line([P(xm), P(yb - 50), P(xm), P(yb + 50)], fill=YEL + (255,), width=I(6))
        text(d, (xm, yb + 80), "MORTAL", 36, YEL)
        counter(d, lambda v: f"×{int(round(v))}", 820, yb + 92, t, st(5) + 0.4, 2.8, 70, MAG, 5)
        if u > 3.3: stamp(img, "EN 1 SOLO DÍA", 600, 620, t, st(5) + 3.3, size=66, face=RED, rot=-4)
    elif i == 6:
        io_sky(img)
        jupiter(img, 540, 760, 300, t)
        io_ground(img, t, 1180)
        plume(img, 160, 1190, 420, t, 1.0, seed=8); plume(img, 930, 1200, 330, t, 1.0, col=(255, 210, 110), seed=9)
        walker(img, 540, 1110, 0.42, t, arms=0.3)
        pill(img, 540, 330, "¿CUÁNTAS HORAS", 70, t, st(6) + 0.1, face=YEL)
        pill(img, 540, 470, "AGUANTARÍAS EN ÍO?", 62, t, st(6) + 0.4, face=YEL)
        if t > en(6) - 1.5: pill(img, 540, 640, "SÍGUEME · PARTE 2", 56, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(2) + 2.8, st(3) + 2.8, st(5) + 3.3]
