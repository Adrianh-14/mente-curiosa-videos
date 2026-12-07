# VOLCÁN — escenas premium (se ejecuta dentro de engine/viral.py)
LAVA = (255, 120, 30); LAVAY = (255, 210, 80); ROCK = (52, 38, 36); ROCK2 = (82, 60, 52); ASH = (120, 112, 110)
_VK = {}
def vsky(img, dark=0.0, red=1.0, blue=0.0):
    key = (round(dark, 2), round(red, 2), round(blue, 2))
    if key not in _VK:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None, None]
        top = np.array([14, 8, 24.0]) * (1 - blue) + np.array([20, 50, 110.0]) * blue
        mid = np.array([70, 22, 30.0]) * (1 - blue) + np.array([80, 120, 180.0]) * blue
        hz = np.array([230, 90, 30.0]) * red * (1 - blue) + np.array([200, 160, 130.0]) * blue
        f1 = np.clip(y / 0.5, 0, 1); f2 = np.clip((y - 0.45) / 0.35, 0, 1) ** 1.6
        arr = top * (1 - f1) + mid * f1
        arr = arr * (1 - f2) + hz * f2
        arr = arr * (1 - 0.7 * dark) + np.zeros((1, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        if len(_VK) > 10: _VK.clear()
        _VK[key] = im
    img.paste(_VK[key], (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    r = np.random.RandomState(3)
    for k in range(60):
        x, y = r.rand() * W, 250 + r.rand() * 500
        d.ellipse([P(x - 2), P(y - 2), P(x + 2), P(y + 2)], fill=(255, 230, 220, int(60 + 80 * r.rand() * (1 - blue))))

def volcano(img, cx, base, w, h, cw, t, lava=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    top = base - h
    pts = [(cx - w, base)]
    for k in range(13):
        f = k / 12; pts.append((cx - w + (w - cw) * f, base - h * (f ** 0.8) + 10 * math.sin(k * 2.1)))
    pts += [(cx + cw, top)]
    for k in range(13):
        f = 1 - k / 12; pts.append((cx + w - (w - cw) * f, base - h * (f ** 0.8) + 10 * math.sin(k * 1.7)))
    pts += [(cx + w, base), (cx + w, H), (cx - w, H)]
    d.polygon([(P(a), P(b)) for a, b in pts], fill=ROCK + (255,))
    # cara iluminada izquierda
    lp = [(cx - w, base)] + [(cx - w + (w - cw) * (k / 12), base - h * ((k / 12) ** 0.8)) for k in range(13)] + [(cx - cw * 0.2, top + 30), (cx - w * 0.25, base)]
    d.polygon([(P(a), P(b)) for a, b in lp], fill=ROCK2 + (255,))
    for k in range(9):  # grietas
        x0 = cx - w * 0.7 + k * w * 0.18; y0 = base - 40 - (k % 3) * 60
        d.line([P(x0), P(y0), P(x0 + 30), P(y0 - 50), P(x0 + 10), P(y0 - 100)], fill=(30, 20, 20, 255), width=I(5))
    if lava > 0:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for sx, ln, wob in ((-1, 0.75, 1.3), (1, 0.55, 2.2), (-0.2, 0.9, 0.7)):
            L_ = h * ln * lava; prev = None
            for k in range(30):
                f = k / 29; y = top + 10 + L_ * f
                x = cx + sx * (cw * 0.6 + (w - cw) * 0.55 * f * (h * f * ln) / max(1, h * ln)) + 18 * math.sin(f * 9 + wob)
                if prev: dl.line([P(prev[0]), P(prev[1]), P(x), P(y)], fill=LAVA + (255,), width=I(26 - 12 * f))
                prev = (x, y)
        g = lay.filter(ImageFilter.GaussianBlur(P(14)))
        img.alpha_composite(g); img.alpha_composite(lay)
        glow2(img, cx, top, cw * 1.5, (255, 140, 40), int(200 * lava), 8)
        d.ellipse([P(cx - cw), P(top - 16), P(cx + cw), P(top + 22)], fill=LAVAY + (255,))
    return top

def fountain(img, cx, top, t, n=46, k=1.0, hmax=420):
    d = ImageDraw.Draw(img, "RGBA")
    r = np.random.RandomState(11)
    for j in range(n):
        ph = (t * (0.7 + 0.5 * r.rand()) + r.rand()) % 1
        vx = (r.rand() - 0.5) * 520; vh = hmax * (0.5 + 0.5 * r.rand()) * k
        x = cx + vx * ph; y = top - vh * 4 * ph * (1 - ph)
        rr = 7 + 10 * r.rand()
        c = LAVAY if r.rand() > 0.5 else LAVA
        glow(d, x, y, rr * 1.4, LAVA, 80, 4)
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=c + (255,))

def plume(img, cx, top, t, k=1.0, col=(70, 62, 64), height=600, spread=1.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(21)
    for j in range(26):
        ph = (t * 0.12 + j / 26) % 1
        y = top - 40 - ph * height * k
        x = cx + (r.rand() - 0.5) * 120 + ph * ph * 260 * spread * (r.rand() - 0.3)
        rr = 60 + 170 * ph * spread
        c = tuple(int(v * (0.8 + 0.4 * r.rand())) for v in col)
        dl.ellipse([P(x - rr), P(y - rr * 0.8), P(x + rr), P(y + rr * 0.8)], fill=c + (int(230 * (1 - ph * 0.5)),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(10))))

def lava_lake(img, t, y0=950, crust=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    Wp = W
    d.rectangle([0, P(y0), P(W), P(H)], fill=LAVA + (255,))
    for k in range(6):
        d.rectangle([0, P(y0 + k * 8), P(W), P(y0 + k * 8 + 8)], fill=LAVAY + (255 - k * 40,))
    r = np.random.RandomState(5)
    for j in range(22):  # placas de costra
        x = (r.rand() * 1300 + t * 18 * (r.rand() - 0.5)) % 1300 - 110; y = y0 + 40 + r.rand() * 460
        w = 70 + 90 * r.rand(); h = 18 + 26 * r.rand()
        pts = [(x - w, y), (x - w * 0.5, y - h), (x + w * 0.6, y - h * 0.8), (x + w, y + 2), (x + w * 0.4, y + h * 0.7), (x - w * 0.6, y + h * 0.6)]
        d.polygon([(P(a), P(b)) for a, b in pts], fill=(60, 26, 18, int(240 * crust)))
    for j in range(7):  # burbujas
        ph = (t * 0.8 + j * 0.37) % 1
        x = 90 + (j * 157) % 900; y = y0 + 70 + (j * 83) % 380
        rr = 10 + 46 * ph
        if ph < 0.9:
            d.ellipse([P(x - rr), P(y - rr * 0.6), P(x + rr), P(y + rr * 0.6)], fill=LAVAY + (255,), outline=(255, 90, 20, 255), width=I(5))
        else:
            for a in range(6):
                an = a * 1.05; d.ellipse([P(x + math.cos(an) * 60 - 7), P(y - 30 + math.sin(an) * 30 - 7), P(x + math.cos(an) * 60 + 7), P(y - 30 + math.sin(an) * 30 + 7)], fill=LAVAY + (255,))
    glow2(img, 540, y0, 420, (255, 150, 50), 90, 6)

def crater_walls(img, y0=950):
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(0, P(240)), (P(250), P(240)), (P(200), P(500)), (P(260), P(760)), (P(150), P(y0 + 40)), (0, P(y0 + 80))], fill=ROCK + (255,))
    d.polygon([(P(W), P(240)), (P(830), P(240)), (P(880), P(520)), (P(800), P(780)), (P(930), P(y0 + 40)), (P(W), P(y0 + 80))], fill=ROCK + (255,))
    d.polygon([(P(200), P(500)), (P(260), P(760)), (P(150), P(y0 + 40)), (P(120), P(700))], fill=(140, 60, 30, 255))
    d.polygon([(P(880), P(520)), (P(800), P(780)), (P(930), P(y0 + 40)), (P(960), P(700))], fill=(140, 60, 30, 255))

def oven(d, x, y, s):
    OUT = (20, 20, 26, 255)
    d.rounded_rectangle([P(x - 110 * s), P(y - 90 * s), P(x + 110 * s), P(y + 90 * s)], P(18 * s), fill=(220, 222, 230, 255), outline=OUT, width=I(6 * s))
    d.rounded_rectangle([P(x - 85 * s), P(y - 40 * s), P(x + 85 * s), P(y + 70 * s)], P(10 * s), fill=(40, 30, 30, 255), outline=OUT, width=I(5 * s))
    d.rectangle([P(x - 70 * s), P(y - 25 * s), P(x + 70 * s), P(y + 55 * s)], fill=(255, 130, 50, 255))
    for k in range(3): d.ellipse([P(x - 70 * s + k * 50 * s), P(y - 78 * s), P(x - 46 * s + k * 50 * s), P(y - 54 * s)], fill=OUT)

def glass(d, x, y, s, col, lvl, label):
    OUT = (20, 20, 26, 255)
    d.rounded_rectangle([P(x - 80 * s), P(y - 160 * s), P(x + 80 * s), P(y + 120 * s)], P(18 * s), fill=(255, 255, 255, 70), outline=WHITE + (255,), width=I(6))
    d.rounded_rectangle([P(x - 72 * s), P(y + 120 * s - 270 * s * lvl), P(x + 72 * s), P(y + 112 * s)], P(14 * s), fill=col + (255,))
    text(d, (x, y + 190 * s), label, 46, WHITE)

def ash_cloud(img, t, front, y_top, y_bot, dark=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(8)
    for j in range(46):
        fx = r.rand(); x = front - fx * 1300 + 30 * math.sin(t * 2 + j)
        slope = y_top + (y_bot - y_top) * clamp((x + 100) / 1200)
        y = slope - r.rand() * 260 + 20 * math.sin(t * 3 + j)
        rr = 70 + 110 * r.rand() + 30 * math.sin(t * 2.5 + j)
        g = int(150 - 90 * dark - 50 * r.rand())
        dl.ellipse([P(x - rr), P(y - rr * 0.8), P(x + rr), P(y + rr * 0.8)], fill=(g + 10, g, g - 5, 245))
    for j in range(10):  # brillo interno
        x = front - 100 - r.rand() * 900; slope = y_top + (y_bot - y_top) * clamp((x + 100) / 1200)
        dl.ellipse([P(x - 50), P(slope - 60), P(x + 50), P(slope + 10)], fill=(255, 120, 40, 90))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(7))))

_SUB = {}
def subshade(img):
    if "s" not in _SUB:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(40):
            y = 1340 + k * 15; dl.rectangle([0, P(y), P(W), P(y + 15)], fill=(25, 10, 8, min(225, int(k * 9))))
        _SUB["s"] = lay
    img.alpha_composite(_SUB["s"])

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        vsky(img, 0.0, 1.0)
        z = 1 + 0.12 * eo(clamp(t / (en(0) - 0.6)))
        top = volcano(img, 540, 1340, 620 * z, 560 * z, 90 * z, t)
        plume(img, 540, top, t, 1.0, height=500)
        fountain(img, 540, top, t, n=40, hmax=380)
        figure(img, 540 - 90 * z - 20, top - 70, 0.45, col=(60, 160, 255), arms=0.3, wave=True, t=t)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 280, 470, "EN ERUPCIÓN", 54, t, 1.0, face=LAVA)
        if t > en(0) - 0.8: stamp(img, "¡TE ASOMAS!", 720, 560, t, en(0) - 0.8, size=82, rot=6)
    elif i == 1:
        vsky(img, 0.3, 1.0)
        lava_lake(img, t, 960)
        crater_walls(img, 960)
        hk = eo(clamp((u - 0.2) / 2.0))
        thermo(d, 190, 640, 0.15 + 0.8 * hk, "", RED)
        counter(d, lambda v: f"+{int(v)} °C", 600, 470, t, st(1) + 0.2, 2.0, 120, YEL, 1000)
        if u > 2.2:
            a = back((u - 2.2) / 0.4)
            oven(d, 520, 730, 0.8)
            text(d, (760, 730), "×5", 120, WHITE, a=255 * clamp((u - 2.2) / 0.3))
        subshade(img)
        if u > 3.6: stamp(img, "¡5 HORNOS!", 540, 1220, t, st(1) + 3.6, size=80, rot=-4)
    elif i == 2:
        vsky(img, 0.3, 1.0)
        lava_lake(img, t, 1000)
        crater_walls(img, 1000)
        fall = eo(clamp((u - 0.2) / 1.2))
        bob = 8 * math.sin(t * 3) if fall >= 1 else 0
        fy = 380 + 640 * fall + bob
        figure(img, 540, fy, 0.8, rot=90 * fall if fall < 1 else 90, col=(60, 160, 255), arms=0.8, legs=0.5)
        if fall >= 1: glow2(img, 540, 1030, 140, (255, 200, 80), 110, 5)
        if u > 1.8:
            glass(d, 200, 560, 0.7, (80, 160, 255), 0.33, "AGUA")
            glass(d, 880, 560, 0.7, LAVA, 1.0, "LAVA")
            pill(img, 540, 520, "3× MÁS DENSA", 52, t, st(2) + 2.0, face=YEL)
        subshade(img)
        if u > 3.4: stamp(img, "¡FLOTAS!", 540, 800, t, st(2) + 3.4, size=86, rot=5)
    elif i == 3:
        vsky(img, 0.1, 0.8)
        top = volcano(img, 220, 1380, 700, 900, 70, t, lava=0.6)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(3): house(d, 640 + k * 150, 1300 - (k % 2) * 20, 0.9)
        for k in range(3): tree(d, 710 + k * 150, 1350, 0.6)
        front = -200 + 1100 * eo(clamp((u - 0.2) / 4.6))
        ash_cloud(img, t, front, top + 120, 1340)
        speedlines(d, t, 12, (230, 220, 210), dirx=1, a=120)
        counter(d, lambda v: f"+{int(v)} KM/H", 680, 420, t, st(3) + 0.4, 1.8, 110, YEL, 100)
        if u > 3.8: stamp(img, "¡CORRE!", 760, 600, t, st(3) + 3.8, size=86, rot=-6)
    elif i == 4:
        vsky(img, 0.6, 0.6)
        ash_cloud(img, t * 0.6, 1500, 300, 1200, dark=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        burn = clamp(u / 2.5)
        for k in range(5):
            x = 160 + k * 190
            tree(d, x, 1340, 0.6, bend=0.6 * burn)
            if burn > 0.3: glow(d, x + 50 * burn, 1150, 50, (255, 110, 30), int(180 * burn))
        hk = eo(clamp((u - 0.2) / 1.8))
        thermo(d, 200, 700, 0.2 + 0.75 * hk, "", RED)
        counter(d, lambda v: f"{int(v)} °C", 620, 620, t, st(4) + 0.2, 1.8, 150, YEL, 700)
        if u > 2.3: stamp(img, "¡ARRASA TODO!", 600, 860, t, st(4) + 2.3, size=74, rot=5)
    elif i == 5:
        vsky(img, 0.0, 0.0, blue=1.0)
        k = eo(clamp((u - 0.2) / 3.6))
        base = 1300; ytop = base - 900 * k
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(4)
        for j in range(60):
            f = j / 59; y = base - (base - ytop) * f
            if f > 0.85: rr = 90 + 260 * (f - 0.85) / 0.15
            else: rr = 70 + 50 * f
            x = 520 + (r.rand() - 0.5) * 80 + (f > 0.85) * (r.rand() - 0.5) * 300
            g = int(110 + 50 * r.rand())
            dl.ellipse([P(x - rr), P(y - rr * 0.7), P(x + rr), P(y + rr * 0.7)], fill=(g, g - 6, g - 12, 250))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(6))))
        d = ImageDraw.Draw(img, "RGBA")
        volcano(img, 520, 1380, 380, 160, 60, t, lava=0.8)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(950), P(base), P(950), P(base - 900)], fill=WHITE + (230,), width=I(6))
        for km in range(0, 41, 10):
            y = base - 900 * km / 40
            d.line([P(925), P(y), P(975), P(y)], fill=WHITE + (255,), width=I(6))
            text(d, (900, y), f"{km}", 40, WHITE, anchor="rm")
        plane(d, 780, base - 900 * 10 / 40, 0.28)
        text(d, (780, base - 225 + 50), "AVIÓN", 34, WHITE)
        counter(d, lambda v: f"{int(v)} KM", 300, 420, t, st(5) + 0.2, 3.6, 110, YEL, 40)
        if u > 3.0: pill(img, 300, 560, "PINATUBO · 1991", 46, t, st(5) + 3.0, face=YEL)
    elif i == 6:
        sky(img, t, 0)
        put_sphere(img, 540, 760, 330, t * 0.05)
        d = ImageDraw.Draw(img, "RGBA")
        r = np.random.RandomState(13); nshow = int(60 * clamp((u - 0.2) / 2.6))
        for j in range(60):
            a = r.rand() * 6.283; rr = 300 * math.sqrt(r.rand())
            if j < nshow:
                x, y = 540 + math.cos(a) * rr, 760 + math.sin(a) * rr
                glow(d, x, y, 10, (255, 90, 40), 160, 4)
                d.ellipse([P(x - 7), P(y - 7), P(x + 7), P(y + 7)], fill=(255, 80, 50, 255))
        counter(d, lambda v: f"{int(v)}", 540, 330, t, st(6) + 0.2, 2.6, 120, YEL, 1350)
        if u < 3.6: pill(img, 540, 1180, "VOLCANES ACTIVOS", 52, t, st(6) + 0.6, face=LAVA)
        if u > 3.6: share_plane(img, t, st(6) + 3.6, y=1080)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.6, st(2) + 3.4, st(3) + 3.8, st(4) + 2.3]
