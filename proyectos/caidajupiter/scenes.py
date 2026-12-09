# CAÍDA EN JÚPITER (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Paleta: ámbar / crema / óxido, con acentos violeta-cian en lo profundo (distinto del azul de la Fosa)
AMB = (240, 170, 90); CREAM = (250, 228, 190); RUST = (170, 80, 40); VIO = (150, 90, 255); HOT = (255, 120, 40)

_LR = (270, 480)
def _clouds_arr(t, depth=0.0, seed=1):
    w, h = _LR
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    warp = 0.035 * np.sin(x * 9 + t * 0.9 + y * 7) + 0.02 * np.sin(x * 23 - t * 1.3 + seed)
    yy = y + warp
    b = np.sin(yy * 38 + seed) * 0.5 + 0.5
    b2 = np.sin(yy * 91 + x * 3 + t * 0.4) * 0.5 + 0.5
    v = 0.65 * b + 0.35 * b2
    c0 = np.array(CREAM, float); c1 = np.array(AMB, float); c2 = np.array(RUST, float)
    col = np.where(v[..., None] > 0.5, c0 * (v[..., None] - 0.5) * 2 + c1 * (1 - (v[..., None] - 0.5) * 2),
                   c1 * v[..., None] * 2 + c2 * (1 - v[..., None] * 2))
    # oscurece con la profundidad y tiñe de violeta
    dk = np.array([18, 10, 30.0])
    col = col * (1 - depth * 0.88) + dk * depth * 0.88
    vign = 1 - 0.35 * ((x - 0.5) ** 2 * 2.2 + (y - 0.5) ** 2 * 1.2)
    return np.clip(col * vign[..., None], 0, 255)

def clouds_bg(img, t, depth=0.0, seed=1):
    a = _clouds_arr(t, depth, seed).astype("uint8")
    im = Image.fromarray(a).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(im, (0, 0))

def wisps(img, t, depth=0.0, n=9, speed=900, seed=3, col=CREAM):
    """jirones de nube que pasan hacia arriba (sensación de caída)"""
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(seed)
    c = tuple(int(v * (1 - 0.8 * depth)) for v in col)
    for k in range(n):
        x = r.rand() * W; sp = speed * (0.6 + 0.8 * r.rand())
        y = (r.rand() * 2400 - t * sp) % 2300 - 300
        w = 180 + 260 * r.rand(); h = 50 + 60 * r.rand()
        dl.ellipse([P(x - w), P(y - h), P(x + w), P(y + h)], fill=c + (int(110 + 60 * r.rand()),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(14))))

def heat_aura(img, x, y, r, k, col=HOT):
    if k <= 0: return
    d = ImageDraw.Draw(img, "RGBA"); glow(d, x, y, r, col, int(170 * k), 8)

def red_spot(img, cx, cy, R, t):
    """vórtice de la Gran Mancha Roja (numpy, espiral)"""
    n = int(R * 2 / 2)
    yy, xx = np.mgrid[-1:1:n * 1j, -1.35:1.35:int(n * 1.35) * 1j]
    rr = np.sqrt(xx ** 2 / 1.0 + yy ** 2 / 0.55)
    ang = np.arctan2(yy, xx) + t * 1.6 * (1.2 - rr) + rr * 5
    sw = np.sin(ang * 3 + rr * 12) * 0.5 + 0.5
    base = np.array([200, 70, 45.0]) * (1 - rr[..., None] * 0.4) + np.array([255, 190, 140.0]) * sw[..., None] * 0.35
    a = np.clip((1.05 - rr) * 6, 0, 1) * 255
    arr = np.dstack([np.clip(base, 0, 255), a]).astype("uint8")
    im = Image.fromarray(arr, "RGBA").resize((I(R * 2 * 1.35), I(R * 2)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(P(2)))
    d = ImageDraw.Draw(img, "RGBA"); glow(d, cx, cy, R * 0.9, (255, 90, 60), 90, 6)
    img.alpha_composite(im, (int(P(cx) - im.width / 2), int(P(cy) - im.height / 2)))

def jupiter(img, x, y, R, t, light=(-0.5, -0.35, 0.79)):
    put_sphere(img, x, y, R, t * 0.18, kind="jupiter", atmo=(255, 190, 120), light=light)

def h_ocean(img, t, y0=1000):
    """océano de hidrógeno líquido: superficie violeta-plateada que brilla"""
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    pts = [(0, P(H))] + [(P(x), P(y0 + 16 * math.sin(x / 70 + t * 3) + 9 * math.sin(x / 23 - t * 5))) for x in range(0, W + 12, 12)] + [(P(W), P(H))]
    dl.polygon(pts, fill=(40, 30, 90, 255))
    for k in range(9):
        yk = y0 + 40 + k * 42
        pts = [(P(x), P(yk + 8 * math.sin(x / 50 + t * 4 + k))) for x in range(0, W + 12, 12)]
        dl.line(pts, fill=(170, 150, 255, max(30, 150 - k * 14)), width=I(5))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA"); glow(d, 540, y0, 300, (140, 110, 255), 110, 7)

def stopwatch(d, x, y, r, frac, col=YEL):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(14, 10, 24, 255), outline=WHITE + (255,), width=I(10))
    d.rectangle([P(x - 22), P(y - r - 46), P(x + 22), P(y - r - 8)], fill=WHITE + (255,))
    if frac > 0: d.pieslice([P(x - r + 18), P(y - r + 18), P(x + r - 18), P(y + r - 18)], -90, -90 + 360 * frac, fill=col + (255,))
    an = math.radians(-90 + 360 * frac)
    d.line([P(x), P(y), P(x + math.cos(an) * r * 0.8), P(y + math.sin(an) * r * 0.8)], fill=WHITE + (255,), width=I(10))
    d.ellipse([P(x - 16), P(y - 16), P(x + 16), P(y + 16)], fill=WHITE + (255,))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 1, 0.35)
        jupiter(img, 540, 1330, 640, t, light=(0.45, -0.55, 0.7))
        k = eo(clamp(t / (en(0) - 0.6)))
        ax, ay = 820 - 250 * k, 520 + 330 * k
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(6):
            d.line([P(ax + 40 + j * 14), P(ay - 60 - j * 30), P(ax + 120 + j * 30), P(ay - 220 - j * 40)], fill=(255, 255, 255, 110), width=I(5))
        heat_aura(img, ax, ay, 70, k * 0.8)
        astronaut(img, ax, ay, 0.42, rot=-30 + 20 * math.sin(t * 3), arms=0.95, legs=0.7, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 230, 430, "PARTE 1", 54, t, 0.2, face=RED, fg=WHITE)
        pill(img, 260, 530, "JÚPITER", 54, t, 0.6, face=AMB)
        if t > en(0) - 1.0: stamp(img, "¡NO HAY SUELO!", 540, 1250, t, en(0) - 1.0, size=84, rot=-5)
    elif i == 1:
        clouds_bg(img, t, 0.08, seed=1)
        wisps(img, t, 0.0, n=10, speed=1000)
        x = 380 + 25 * math.sin(t * 1.7); y = 820 + 20 * math.sin(t * 2.3)
        astronaut(img, x, y, 0.6, rot=12 * math.sin(t * 2), arms=0.9, legs=0.6, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        ck = eo(clamp((u - 0.2) / 1.6))
        thermo(d, 900, 720, 0.9 - 0.8 * ck, "", CYAN)
        counter(d, lambda v: f"-{int(v)} °C", 700, 400, t, st(1) + 0.2, 1.6, 110, CYAN, 145)
        if u > 2.0:
            pill(img, 540, 1090, "TÚ: 70 KG", 48, t, st(1) + 2.0, face=WHITE)
            counter(d, lambda v: f"{int(70 + v)} KG", 540, 1210, t, st(1) + 2.3, 1.2, 110, YEL, 107)
        if u > 3.4: stamp(img, "¡×2.5 MÁS PESADO!", 540, 1320, t, st(1) + 3.4, size=62, rot=4)
    elif i == 2:
        clouds_bg(img, t * 1.6, 0.15, seed=4)
        red_spot(img, 540, 760, 330, t)
        sk = eo(clamp((u - 1.4) / 0.8))
        if sk > 0:
            put_sphere(img, 860, 1010, 120 * sk, t * 0.2, kind="earth", light=(-0.6, -0.4, 0.7))
            d = ImageDraw.Draw(img, "RGBA")
            if sk > 0.9: text(d, (860, 1170), "LA TIERRA", 44, CYAN)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, 14, CREAM, dirx=-1, a=120)
        astronaut(img, 210 + 90 * math.sin(t * 5), 1100, 0.32, rot=t * 260, arms=0.95, legs=0.8, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)} km/h", 540, 380, t, st(2) + 0.3, 2.0, 112, YEL, 640)
        if u > 3.8: stamp(img, "¡MÁS GRANDE QUE LA TIERRA!", 540, 1320, t, st(2) + 3.8, size=52, rot=-4)
    elif i == 3:
        dk = clamp(u / 5.0)
        clouds_bg(img, t, 0.35 + 0.3 * dk, seed=7)
        wisps(img, t, 0.4 + 0.3 * dk, n=8, speed=1300, seed=8)
        y = 760 + 30 * math.sin(t * 2)
        heat_aura(img, 540, y - 40, 120, 0.5 + 0.4 * dk)
        d = ImageDraw.Draw(img, "RGBA")
        probe(d, 540, y, 1.4, t)
        pill(img, 540, 400, "SONDA GALILEO · 1995", 54, t, st(3) + 0.2, face=CYAN)
        mins = 58 * clamp((u - 1.6) / 2.6)
        timechip(img, f"{int(mins):02d} MIN", t, st(3) + 1.4, y=1150, col=RED)
        if u > 4.3: stamp(img, "¡SOLO 58 MINUTOS!", 540, 1310, t, st(3) + 4.3, size=66, rot=4)
    elif i == 4:
        clouds_bg(img, t, 0.75, seed=9)
        ck = eo(clamp((u - 0.2) / 1.8))
        d = ImageDraw.Draw(img, "RGBA")
        # paredes de presión que se cierran
        for sx in (-1, 1):
            xw = 540 + sx * (520 - 300 * ck)
            x0, x1 = (0, xw) if sx < 0 else (xw, W)
            d.rectangle([P(x0), P(330), P(x1), P(1360)], fill=(70, 40, 110, 235))
            for k in range(6):
                ya = 420 + k * 160
                d.polygon([(P(xw), P(ya - 30)), (P(xw + sx * 70), P(ya)), (P(xw), P(ya + 30))], fill=VIO + (255,))
        dead = st(4) + 2.2
        sq = 1 - 0.45 * ck
        if t < dead:
            lay = layer(); probe(ImageDraw.Draw(lay, "RGBA"), 540, 800, 1.1, t)
            lay = lay.transform(lay.size, Image.AFFINE, (1 / sq, 0, P(540) - P(540) / sq, 0, 1, 0), resample=Image.BILINEAR)
            img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        flash(d, 540, 780, t, dead, (200, 160, 255))
        counter(d, lambda v: f"PRESIÓN ×{int(v)}", 540, 420, t, st(4) + 0.2, 1.8, 92, YEL, 23)
        if u > 2.3: stamp(img, "¡APLASTADA!", 540, 1300, t, st(4) + 2.3, size=84, rot=-5)
    elif i == 5:
        dk = clamp(u / 2.0)
        clouds_bg(img, t, 0.85 + 0.1 * dk, seed=11)
        h_ocean(img, t, 1080 - 120 * eo(dk))
        d = ImageDraw.Draw(img, "RGBA")
        ay = 600 + 260 * eo(dk)
        glow(d, 470, ay, 60, CYAN, 90)
        astronaut(img, 470, ay, 0.36, rot=180 + 10 * math.sin(t * 2), arms=0.9, legs=0.5, t=t)
        depth_gauge(img, 1600 * eo(clamp(u / 2.4)), 1600, unit="km", col=VIO, x=980, y0=380, y1=1180)
        if u > 1.0: pill(img, 470, 400, "HIDRÓGENO LÍQUIDO", 52, t, st(5) + 1.0, face=VIO, fg=WHITE)
        if u > 3.0: stamp(img, "¡UN OCÉANO SIN FONDO!", 540, 1320, t, st(5) + 3.0, size=60, rot=4)
    elif i == 6:
        sky(img, t, 2, 0.3)
        jupiter(img, 540, 1250, 360, t, light=(-0.4, -0.5, 0.77))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 360), "¿CUÁNTOS MINUTOS", 84, WHITE, stroke=8)
        text(d, (540, 460), "AGUANTARÍAS TÚ?", 84, YEL, stroke=8)
        fr = clamp((u - 0.4) / 3.0)
        stopwatch(d, 540, 720, 150, fr, AMB)
        if u > 0.8: pill(img, 540, 950, "GALILEO: 58 MIN", 46, t, st(6) + 0.8, face=CYAN)
        if t > en(6) - 1.5: pill(img, 540, 1080, "SÍGUEME · PARTE 2", 62, t, en(6) - 1.5, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 1.0, st(1) + 3.4, st(2) + 3.8, st(3) + 4.3, st(4) + 2.2, st(5) + 3.0]
