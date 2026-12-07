# HORMIGA — escenas premium (se ejecuta dentro de engine/viral.py)
ANT = (120, 44, 28); ANT2 = (175, 78, 46); LEAF = (70, 160, 70); LEAF2 = (40, 120, 55)
_GB = {}
def garden_bg(img, t, dark=0.0, warm=0.0):
    key = (round(dark, 2), round(warm, 2))
    if key not in _GB:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None, None]
        top = np.array([120, 190, 235.0]) * (1 - warm) + np.array([255, 190, 120.0]) * warm
        mid = np.array([150, 205, 140.0])
        low = np.array([40, 95, 50.0])
        f1 = np.clip(y / 0.55, 0, 1); f2 = np.clip((y - 0.5) / 0.4, 0, 1)
        arr = top * (1 - f1) + mid * f1
        arr = arr * (1 - f2) + low * f2
        arr = arr * (1 - 0.6 * dark) + np.zeros((1, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay, "RGBA")
        r = np.random.RandomState(5)
        for j in range(26):  # bokeh
            x, yy, rr = r.rand() * W, 250 + r.rand() * 900, 30 + 90 * r.rand()
            c = [(255, 255, 220), (255, 200, 230), (200, 255, 200)][j % 3]
            dl.ellipse([P(x - rr), P(yy - rr), P(x + rr), P(yy + rr)], fill=c + (int(50 + 50 * r.rand()),))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(12))))
        if len(_GB) > 8: _GB.clear()
        _GB[key] = im
    img.paste(_GB[key], (0, 0))

def blades(img, t, base=1420, n=14, h=700, seed=2, col=LEAF2, sway=1.0):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    for j in range(n):
        x = -40 + j * (1160 / n) + 40 * r.rand(); hh = h * (0.6 + 0.5 * r.rand()); w = 26 + 30 * r.rand()
        bend = (60 + 80 * r.rand()) * (1 if r.rand() > 0.5 else -1) + sway * 14 * math.sin(t * 1.4 + j)
        pts = []
        for k in range(11):
            f = k / 10; xx = x + bend * f * f; yy = base - hh * f
            pts.append((xx - w * (1 - f) / 2, yy))
        for k in range(10, -1, -1):
            f = k / 10; xx = x + bend * f * f; yy = base - hh * f
            pts.append((xx + w * (1 - f) / 2, yy))
        c = tuple(int(v * (0.8 + 0.4 * r.rand())) for v in col)
        d.polygon([(P(a), P(b)) for a, b in pts], fill=c + (255,))
        d.line([(P(x + bend * f * f), P(base - hh * f)) for f in np.linspace(0, 0.9, 8)], fill=(150, 220, 130, 120), width=I(3))

def ground(d, y=1300):
    d.rectangle([0, P(y), P(W), P(H)], fill=(92, 64, 40, 255))
    r = np.random.RandomState(9)
    for j in range(70):
        x, yy, rr = r.rand() * W, y + 10 + r.rand() * 600, 4 + 12 * r.rand()
        g = int(120 + 60 * r.rand())
        d.ellipse([P(x - rr), P(yy - rr * 0.7), P(x + rr), P(yy + rr * 0.7)], fill=(g, int(g * 0.8), int(g * 0.6), 255))
    d.rectangle([0, P(y), P(W), P(y + 10)], fill=(70, 130, 60, 255))

def ant(img, x, y, s, t, rot=0, walk=1.0):
    lay = Image.new("RGBA", (I(640 * s), I(420 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = 320 * s, 230 * s
    def Q(a, b): return (P(cx + a * s), P(cy + b * s))
    OUT = (40, 14, 10, 255)
    for k, lx in enumerate((-60, 0, 60)):  # patas
        ph = math.sin(t * 14 * walk + k * 2.1)
        for side in (-1, 1):
            p = ph * side
            kx, ky = lx + 30 * p, 60
            fx, fy = lx + (lx * 0.9) + 50 * p, 130
            d.line([Q(lx, 10), Q(kx, ky - 40), Q(fx, fy)], fill=OUT, width=I(9 * s), joint="curve")
    d.ellipse([Q(-250, -60), Q(-70, 70)], fill=ANT + (255,), outline=OUT, width=I(6 * s))   # abdomen
    d.ellipse([Q(-205, -45), Q(-130, 0)], fill=ANT2 + (255,))
    d.ellipse([Q(-80, -30), Q(60, 30)], fill=ANT + (255,), outline=OUT, width=I(6 * s))     # tórax
    d.ellipse([Q(50, -70), Q(170, 40)], fill=ANT + (255,), outline=OUT, width=I(6 * s))     # cabeza
    d.ellipse([Q(80, -55), Q(120, -25)], fill=ANT2 + (255,))
    d.ellipse([Q(118, -40), Q(146, -14)], fill=(15, 10, 10, 255)); d.ellipse([Q(126, -35), Q(134, -27)], fill=(255, 255, 255, 230))
    aw = 8 * math.sin(t * 6)
    d.line([Q(130, -60), Q(170, -130), Q(230, -150 + aw)], fill=OUT, width=I(8 * s), joint="curve")
    d.line([Q(110, -62), Q(130, -140), Q(190, -175 - aw)], fill=OUT, width=I(8 * s), joint="curve")
    d.line([Q(160, 20), Q(190, 40)], fill=OUT, width=I(10 * s))
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))

def droplet(img, x, y, r, t, wob=1.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    sq = 1 + 0.03 * math.sin(t * 5) * wob
    dl.ellipse([P(x - r * sq), P(y - r * 0.82 / sq), P(x + r * sq), P(y + r * 0.82 / sq)], fill=(150, 210, 255, 120), outline=(220, 245, 255, 230), width=I(6))
    dl.ellipse([P(x - r * 0.75), P(y + r * 0.25), P(x + r * 0.75), P(y + r * 0.75)], fill=(255, 255, 255, 60))
    img.alpha_composite(lay)
    glow2(img, x - r * 0.45, y - r * 0.42, r * 0.16, (255, 255, 255), 230, 4)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(x - r * 0.55), P(y - r * 0.55), P(x - r * 0.3), P(y - r * 0.34)], fill=(255, 255, 255, 255))

def leaf(d, cx, cy, w, h):
    d.ellipse([P(cx - w), P(cy - h), P(cx + w), P(cy + h)], fill=LEAF + (255,))
    d.chord([P(cx - w), P(cy - h), P(cx + w), P(cy + h)], 0, 180, fill=LEAF2 + (255,))
    d.line([P(cx - w), P(cy), P(cx + w), P(cy)], fill=(180, 230, 150, 255), width=I(6))
    for k in range(-3, 4):
        x = cx + k * w / 4.5
        d.line([P(x), P(cy), P(x + w / 6), P(cy - h * 0.7)], fill=(180, 230, 150, 200), width=I(4))
        d.line([P(x), P(cy), P(x + w / 6), P(cy + h * 0.7)], fill=(180, 230, 150, 160), width=I(4))

def shrew(img, x, y, s, t):
    lay = Image.new("RGBA", (I(700 * s), I(460 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = 350 * s, 250 * s
    def Q(a, b): return (P(cx + a * s), P(cy + b * s))
    FUR = (130, 110, 100, 255); FUR2 = (175, 155, 140, 255); OUT = (50, 40, 36, 255)
    chew = 6 * math.sin(t * 24)
    d.line([Q(-200, 40), Q(-300, 10), Q(-330, -40)], fill=FUR, width=I(18 * s), joint="curve")  # cola
    d.ellipse([Q(-230, -110), Q(110, 120)], fill=FUR, outline=OUT, width=I(6 * s))
    d.ellipse([Q(-170, 0), Q(80, 110)], fill=FUR2)
    d.polygon([Q(60, -90), Q(260 + chew, 10), Q(60, 80)], fill=FUR)
    d.ellipse([Q(230 + chew, -8), Q(270 + chew, 28)], fill=(240, 140, 150, 255))
    d.ellipse([Q(20, -150), Q(110, -50)], fill=(230, 160, 160, 255), outline=OUT, width=I(6 * s))
    d.ellipse([Q(110, -50), Q(140, -20)], fill=(15, 10, 10, 255)); d.ellipse([Q(118, -45), Q(126, -37)], fill=(255, 255, 255, 230))
    for lx in (-140, 0): d.rounded_rectangle([Q(lx, 100), Q(lx + 40, 150)], P(14 * s), fill=(220, 160, 150, 255))
    for k in range(3):
        d.line([Q(220 + chew, 0), Q(300, -30 + k * 30)], fill=(240, 240, 240, 200), width=I(3 * s))
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))

def bugs_pile(d, x, y, n, t):
    r = np.random.RandomState(4)
    for j in range(n):
        row = int((math.sqrt(8 * j + 1) - 1) / 2); col = j - row * (row + 1) // 2
        xx = x + (col - row / 2) * 52 + 6 * r.rand(); yy = y - (30 - row) * 0 - (12 - row) * 0 + row * 44 - 240
        c = [(90, 160, 60), (200, 120, 50), (120, 80, 50), (220, 200, 90)][j % 4]
        d.ellipse([P(xx - 26), P(yy - 20), P(xx + 26), P(yy + 20)], fill=c + (255,), outline=(40, 30, 20, 255), width=I(4))

def ecg(d, t, u, y=1150, col=(255, 90, 110)):
    pts = []
    for k in range(0, 1081, 6):
        ph = (k / 90 + t * 9) % 1
        v = 0
        if 0.40 < ph < 0.46: v = -140 * math.sin((ph - 0.40) / 0.06 * math.pi)
        elif 0.46 < ph < 0.52: v = 60 * math.sin((ph - 0.46) / 0.06 * math.pi)
        pts.append((P(k), P(y + v)))
    d.line(pts, fill=col + (255,), width=I(7))

_SH = {}
def subshade(img):
    if "s" not in _SH:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(40):
            y = 1340 + k * 15; dl.rectangle([0, P(y), P(W), P(y + 15)], fill=(10, 20, 10, min(220, int(k * 9))))
        _SH["s"] = lay
    img.alpha_composite(_SH["s"])

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        garden_bg(img, t)
        blades(img, t, 1420, 12, 380, seed=7)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        k = eo(clamp((t - 0.6) / (en(0) - 1.3)))
        s = 1.25 - 1.07 * k
        figure(img, 560, 1300 - 200 * s, s, col=(60, 160, 255), arms=0.3 + 0.6 * k, wave=k > 0.95, t=t)
        if k > 0.02: glow2(img, 560, 1300 - 200 * s, 120 * s + 40, (255, 255, 255), int(140 * (1 - k)), 5)
        ant(img, 800, 1250, 0.4, t, walk=0.5)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 540, 470, "TAMAÑO: 2 MM", 54, t, 1.0, face=CYAN)
        if t > en(0) - 0.8: stamp(img, "¡TE ENCOGES!", 540, 700, t, en(0) - 0.8, size=84, rot=-5)
    elif i == 1:
        garden_bg(img, t, 0.05)
        skyscraper(d, 250, 1320, 1.1)
        blades(img, t, 1420, 9, 260, seed=3)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1320)
        fall = clamp((u - 0.2) / 3.4)
        fy = 300 + 960 * fall
        sw = 40 * math.sin(t * 2.2) * (1 - fall)
        if fall < 1:
            figure(img, 620 + sw, fy, 0.38, rot=12 * math.sin(t * 3), col=(60, 160, 255), arms=1.0, legs=0.6)
            for k in range(4):
                yy = fy - 70 - k * 46; d.line([P(620 + sw - 20), P(yy), P(620 + sw - 20), P(yy - 30)], fill=WHITE + (170,), width=I(4))
                d.line([P(620 + sw + 20), P(yy - 10), P(620 + sw + 20), P(yy - 40)], fill=WHITE + (170,), width=I(4))
        else:
            figure(img, 620, 1260, 0.38, col=(60, 160, 255), arms=0.9, wave=True, t=t)
        counter(d, lambda v: f"{v:.0f} KM/H", 760, 420, t, st(1) + 0.3, 1.4, 110, YEL, 6)
        pill(img, 760, 540, "HUMANO: ~200 KM/H", 42, t, st(1) + 1.4, face=RED, fg=WHITE)
        if u > 3.9: stamp(img, "¡NI UN RASGUÑO!", 600, 1000, t, st(1) + 3.9, size=74, rot=-5)
    elif i == 2:
        garden_bg(img, t, 0.1)
        blades(img, t, 1420, 10, 420, seed=11)
        d = ImageDraw.Draw(img, "RGBA")
        leaf(d, 540, 1180, 520, 190)
        dk = eo(clamp((u - 0.2) / 1.0))
        r = 80 + 210 * dk
        figure(img, 640, 1000, 0.5, rot=-15 + 10 * math.sin(t * 7), col=(60, 160, 255), arms=1.0, legs=0.5 + 0.4 * math.sin(t * 9))
        droplet(img, 540, 1060 - r * 0.6, r, t)
        pill(img, 540, 450, "TENSIÓN SUPERFICIAL", 52, t, st(2) + 1.6, face=CYAN)
        if u > 3.3: stamp(img, "¡ATRAPADO!", 540, 640, t, st(2) + 3.3, size=88, rot=5)
    elif i == 3:
        garden_bg(img, t, 0.0, 0.3)
        blades(img, t, 1420, 10, 300, seed=4)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        lift = eo(clamp((u - 0.4) / 1.2))
        shake = 3 * math.sin(t * 40) * lift
        figure(img, 540 + shake, 1160, 0.75, col=(60, 160, 255), arms=0.4 + 0.6 * lift, legs=0.4)
        cy = 1180 - 240 * lift
        car(d, 540 + shake, cy + 30, 1.9, (255, 90, 90))
        if lift > 0.9:
            for k in range(6):
                an = k * 1.047 + t * 2; glow(d, 540 + math.cos(an) * 260, cy - 60 + math.sin(an) * 70, 12, YEL, 160, 3)
        ant(img, 850, 1262, 0.3, t)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([P(800), P(1160), P(890), P(1228)], P(10), fill=(250, 250, 245, 255), outline=(200, 200, 200, 255), width=I(4))
        counter(d, lambda v: f"×{int(v)}", 540, 430, t, st(3) + 1.2, 1.8, 150, YEL, 50)
        if u > 3.8: stamp(img, "¡SÚPER FUERZA!", 540, 1250, t, st(3) + 3.8, size=78, rot=-4)
    elif i == 4:
        garden_bg(img, t, 0.15, 0.1)
        blades(img, t, 1420, 8, 260, seed=6)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1240)
        shrew(img, 330, 1110, 0.8, t)
        n = int(21 * clamp((u - 0.8) / 2.8))
        d = ImageDraw.Draw(img, "RGBA")
        bugs_pile(d, 790, 1490 - 280, n, t)
        pill(img, 330, 470, "MUSARAÑA · 1.8 G", 50, t, st(4) + 0.3, face=YEL)
        counter(d, lambda v: f"×{v:.1f}".replace(".0", ""), 790, 700, t, st(4) + 0.8, 2.8, 130, YEL, 2)
        text(d, (790, 800), "SU PESO / DÍA", 44, WHITE)
        if u > 4.4: stamp(img, "¡HAMBRE!", 330, 620, t, st(4) + 4.4, size=88, rot=6)
    elif i == 5:
        garden_bg(img, t, 0.75)
        beat = abs(math.sin(t * math.pi * 6)) ** 3
        glow2(img, 540, 780, 260, (255, 60, 90), int(90 + 110 * beat), 8)
        d = ImageDraw.Draw(img, "RGBA")
        heart(d, 540, 760, 4.2 + 0.5 * beat, (235, 40, 70))
        d.ellipse([P(540 - 150), P(760 - 140), P(540 - 80), P(760 - 90)], fill=(255, 150, 170, 200))
        ecg(d, t, u, 1140)
        counter(d, lambda v: f"{int(v):,}/MIN", 540, 430, t, st(5) + 0.2, 2.2, 120, YEL, 1500)
        if u > 3.2: stamp(img, "¡25 POR SEGUNDO!", 540, 1030, t, st(5) + 3.2, size=72, rot=-5)
    elif i == 6:
        garden_bg(img, t, 0.0, 0.5)
        blades(img, t, 1420, 12, 420, seed=7)
        d = ImageDraw.Draw(img, "RGBA"); ground(d, 1300)
        ant(img, 540 + 30 * math.sin(t * 0.8), 1230, 0.55, t, walk=0.6)
        figure(img, 520 + 30 * math.sin(t * 0.8), 1100, 0.32, col=(60, 160, 255), arms=0.5, wave=True, t=t)
        pill(img, 540, 420, "SÍGUEME · PARTE 2", 56, t, st(6) + 0.3, face=YEL)
        share_plane(img, t, st(6) + 1.8, y=760)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.9, st(2) + 3.3, st(3) + 3.8, st(4) + 4.4, st(5) + 3.2]
