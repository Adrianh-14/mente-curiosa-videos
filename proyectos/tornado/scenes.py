# TORNADO (Parte 1) — supongamos que un tornado te atrapa
BLUE = (60, 160, 255)
_STORM = {}

def storm_img(v):
    if v in _STORM: return _STORM[v]
    Wp, Hp = W * K, H * K
    y = np.linspace(0, 1, Hp)[:, None]; x = np.linspace(-1, 1, Wp)[None, :]
    top = np.array([14, 18, 24.0]); mid = np.array([52, 66, 70.0]); hz = np.array([120, 140, 120.0])
    if v == 1: top, mid, hz = np.array([6, 8, 12.0]), np.array([30, 38, 44.0]), np.array([80, 96, 86.0])
    if v == 2: top, mid, hz = np.array([40, 60, 90.0]), np.array([110, 130, 150.0]), np.array([230, 200, 150.0])
    f = np.clip(y / 0.62, 0, 1)
    arr = top * (1 - f)[..., None] + mid * f[..., None]
    h = np.clip((y - 0.5) / 0.2, 0, 1) ** 1.5
    arr = arr * (1 - h)[..., None] + hz * h[..., None] + 0 * x[..., None]
    r = np.random.RandomState(9 + v)
    n = r.rand(Hp // 90, Wp // 90)
    n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((Wp, Hp), Image.BICUBIC), float) / 255
    arr = arr * (0.75 + 0.45 * n)[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA").filter(ImageFilter.GaussianBlur(P(6)))
    _STORM[v] = im
    return im

def storm_bg(img, t, v=0, ground_y=1260, flash_=True):
    img.paste(storm_img(v), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # nubes rodando
    for row, (yy, col, sp) in enumerate(((300, (30, 36, 42), 18), (380, (44, 52, 58), -12), (450, (58, 66, 70), 9))):
        for k in range(8):
            x = (k * 170 + t * sp + row * 60) % 1400 - 160
            d.ellipse([P(x - 170), P(yy - 70 + (k % 2) * 24), P(x + 170), P(yy + 70 + (k % 2) * 24)], fill=col + (255,))
    # suelo
    pts = [(0, P(H))] + [(P(x), P(ground_y - 18 * math.sin(x / 210))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=(52, 78, 46, 255))
    d.rectangle([0, P(ground_y + 40), P(W), P(H)], fill=(40, 62, 36, 255))
    if flash_:
        ph = (t * 0.55) % 1.0
        if ph < 0.04:
            img.alpha_composite(Image.new("RGBA", img.size, (220, 230, 255, 70)))
            bolt(ImageDraw.Draw(img, "RGBA"), 160 + 700 * ((int(t * 0.55) * 37) % 10) / 10, 330, 260 + 600 * ((int(t * 0.55) * 37) % 10) / 10, 900, t, w=8)

def funnel(img, x, top, bot, wt, wb, t, a=235, lean=0.0, col=(120, 124, 128)):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    n = 46
    for k in range(n):
        f = k / (n - 1)
        y = top + (bot - top) * f
        w = wt * (1 - f) ** 1.6 + wb + 0 * f
        cx = x + lean * f * f * 120 + 18 * math.sin(t * 3 + f * 5)
        sh = 0.78 + 0.22 * math.sin(f * 30 - t * 14)
        c = tuple(int(v * sh) for v in col)
        dl.ellipse([P(cx - w), P(y - w * 0.22 - 6), P(cx + w), P(y + w * 0.22 + 6)], fill=c + (a,))
    # bandas que giran
    for k in range(10):
        f0 = (k / 10 + t * 0.35) % 1.0
        y = top + (bot - top) * f0; w = wt * (1 - f0) ** 1.6 + wb
        cx = x + lean * f0 * f0 * 120 + 18 * math.sin(t * 3 + f0 * 5)
        s0 = (t * 600 + k * 70) % 360
        dl.arc([P(cx - w), P(y - w * 0.22), P(cx + w), P(y + w * 0.22)], s0, s0 + 120, fill=(200, 205, 210, 150), width=I(6))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(2))))
    # polvo en la base
    glow2(img, x + lean * 120, bot, wb * 2.6 + 60, (140, 120, 90), 150, 6)

def debris(img, x, bot, R, t, n=14, seed=4):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(seed)
    for k in range(n):
        h = r.rand(); an = t * (3 + 2 * r.rand()) + k * 1.3
        rr = R * (0.6 + 0.6 * h)
        px = x + math.cos(an) * rr; py = bot - 40 - h * 380 + math.sin(an) * rr * 0.25
        ln = 14 + 26 * r.rand(); ang = an * 2
        dx, dy = math.cos(ang) * ln, math.sin(ang) * ln
        d.line([P(px - dx), P(py - dy), P(px + dx), P(py + dy)], fill=(90, 66, 44, 255), width=I(7))

def hailstone(img, x, y, r):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    dl.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(205, 225, 240, 255), outline=(250, 252, 255, 255), width=I(max(2, r * 0.06)))
    for k in range(3):
        rr = r * (0.75 - k * 0.2)
        dl.ellipse([P(x - rr + r * 0.06), P(y - rr + r * 0.04), P(x + rr + r * 0.06), P(y + rr + r * 0.04)], outline=(235, 245, 255, 200), width=I(max(2, r * 0.035)))
    dl.ellipse([P(x - r * 0.55), P(y - r * 0.6), P(x - r * 0.2), P(y - r * 0.3)], fill=(255, 255, 255, 230))
    img.alpha_composite(lay)

def rain(img, t, n=60, a=120, seed=3):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(seed)
    for j in range(n):
        x = r.rand() * W; ln = 40 + 50 * r.rand(); v = 1600 + 600 * r.rand()
        y = (r.rand() * 1700 + t * v) % 1700 - 200
        dl.line([P(x), P(y), P(x - 20), P(y + ln)], fill=(200, 215, 230, a), width=I(3))
    img.alpha_composite(lay)

def house_layer(s=1.0):
    lay = Image.new("RGBA", (I(260 * s), I(260 * s)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay, "RGBA")
    def Q(a, b): return (P(130 * s + a * s), P(150 * s + b * s))
    dl.rectangle([Q(-80, -60), Q(80, 70)], fill=(240, 228, 205, 255), outline=(40, 30, 20, 255), width=I(5 * s))
    dl.polygon([Q(-100, -55), Q(100, -55), Q(0, -135)], fill=(200, 70, 60, 255), outline=(40, 30, 20, 255))
    dl.rectangle([Q(-18, 10), Q(18, 70)], fill=(120, 80, 50, 255))
    for wx in (-55, 35): dl.rectangle([Q(wx, -30), Q(wx + 24, -6)], fill=(150, 210, 255, 255), outline=(40, 30, 20, 255), width=I(3 * s))
    return lay

def follow_pill(img, t, t0):
    pill(img, 540, 1255, "→ SÍGUEME · PARTE 2 MAÑANA", 40, t, t0, face=CYAN)

def radar(img, t, u):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, P(W), P(H)], fill=(4, 14, 10, 255))
    cx, cy, R = 540, 860, 400
    for k in range(1, 5):
        rr = R * k / 4
        d.ellipse([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)], outline=(40, 200, 110, 120), width=I(3))
    d.line([P(cx - R), P(cy), P(cx + R), P(cy)], fill=(40, 200, 110, 90), width=I(2))
    d.line([P(cx), P(cy - R), P(cx), P(cy + R)], fill=(40, 200, 110, 90), width=I(2))
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    ang = (t * 140) % 360
    for k in range(30):
        dl.pieslice([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], ang - k * 1.5 - 1.5, ang - k * 1.5, fill=(60, 255, 140, int(110 * (1 - k / 30))))
    img.alpha_composite(lay)
    # eco de gancho (firma del tornado)
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    hx, hy = 640, 760
    for k in range(40):
        a = k / 40 * 4.4 + t * 0.6
        rr = 30 + k * 4.2
        px, py = hx + math.cos(a) * rr, hy + math.sin(a) * rr * 0.8
        c = (255, 60, 70) if k < 12 else ((255, 200, 60) if k < 26 else (60, 220, 90))
        dl.ellipse([P(px - 26), P(py - 26), P(px + 26), P(py + 26)], fill=c + (170,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(8))))
    glow2(img, hx, hy, 30 + 6 * math.sin(t * 8), (255, 255, 255), 220, 5)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        storm_bg(img, t, 0)
        funnel(img, 720, 470, 1250, 330, 34, t, lean=-0.4)
        debris(img, 680, 1250, 150, t)
        lift = clamp((u - 1.2) / 1.6)
        fx = 330 + 300 * eo(lift); fy = 1160 - 420 * eo(lift)
        figure(img, fx, fy, 0.42, rot=360 * lift * lift + 25 * lift, col=BLUE, arms=0.3 + 0.7 * lift, legs=0.6 * lift)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 540, 430, "PARTE 1 · TORNADO", 50, t, 0.3, face=YEL)
        if u > 1.0: follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡TE LEVANTA!", 540, 600, t, en(0) - 0.8, size=80, rot=-5)
    elif i == 1:
        storm_bg(img, t, 1)
        funnel(img, 560, 450, 1250, 420, 60, t, a=245)
        debris(img, 560, 1250, 230, t, n=22)
        k = clamp((u - 2.2) / 2.4)
        lay = house_layer(1.0)
        if k > 0: lay = lay.rotate(200 * k * k, resample=Image.BICUBIC, expand=True)
        hx = 300 + 220 * eo(k); hy = 1150 - 560 * eo(k)
        img.alpha_composite(lay, (int(P(hx) - lay.width / 2), int(P(hy) - lay.height / 2)))
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, 14, (220, 230, 240), dirx=1, a=120)
        counter(d, lambda v: f"+{int(v)} KM/H", 540, 560, t, st(1) + 0.3, 1.8, 120, YEL, 320)
        pill(img, 540, 690, "TORNADO EF5", 50, t, st(1) + 1.2, face=RED, fg=WHITE)
        if u > 3.8: stamp(img, "¡ARRANCA CASAS!", 540, 1250, t, st(1) + 3.8, size=74, rot=4)
    elif i == 2:
        storm_bg(img, t, 1, flash_=False)
        r = np.random.RandomState(12)
        for k in range(26):
            x = r.rand() * W; v = 900 + 500 * r.rand(); rr = 8 + 14 * r.rand()
            y = (r.rand() * 1300 + u * v) % 1300 + 200
            if y < 1240: hailstone(img, x, y, rr)
        k = eo(clamp((u - 1.0) / 0.9))
        if u > 1.0:
            bounce = abs(math.sin(clamp((u - 1.9) / 0.6) * math.pi)) * 40 * (1 - clamp((u - 1.9) / 0.6))
            hy = -200 + 1060 * k - bounce
            glow2(img, 540, hy, 220, (180, 220, 255), 90, 6)
            hailstone(img, 540, hy, 190)
            d = ImageDraw.Draw(img, "RGBA")
            if u > 2.3:
                d.line([P(350), P(1100), P(730), P(1100)], fill=YEL + (255,), width=I(8))
                for xx in (350, 730): d.line([P(xx), P(1080), P(xx), P(1120)], fill=YEL + (255,), width=I(8))
                counter(d, lambda v: f"{int(v)} CM", 540, 1170, t, st(2) + 2.3, 1.2, 80, YEL, 20)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 380, "GRANIZO RÉCORD · EE.UU.", 48, t, st(2) + 0.2, face=CYAN)
        if u > 3.8: stamp(img, "¡20 CM DE HIELO!", 540, 560, t, st(2) + 3.8, size=76, rot=-5)
    elif i == 3:
        storm_bg(img, t, 0, ground_y=900, flash_=False)
        r = np.random.RandomState(21)
        n = int(28 * clamp((u - 0.2) / 3.2))
        for k in range(n):
            x = 80 + r.rand() * 920; yb = 960 + r.rand() * 380
            s = 0.35 + 0.35 * (yb - 960) / 380
            funnel(img, x, yb - 420 * s, yb, 130 * s, 8 * s, t + k, a=220)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"+{int(v):,}", 540, 560, t, st(3) + 0.3, 3.0, 150, YEL, 1000)
        text(d, (540, 680), "TORNADOS CADA AÑO", 56, WHITE)
        if u > 3.4: pill(img, 540, 800, "EE.UU. · N.º 1 DEL MUNDO", 48, t, st(3) + 3.4, face=RED, fg=WHITE)
    elif i == 4:
        radar(img, t, u)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 340, "OKLAHOMA · 1999 · RADAR", 46, t, st(4) + 0.2, face=YEL)
        counter(d, lambda v: f"{int(v)} KM/H", 540, 1330 - 50, t, st(4) + 0.8, 2.4, 110, (120, 255, 170), 486)
        if u > 3.6: stamp(img, "¡RÉCORD MUNDIAL!", 540, 480, t, st(4) + 3.6, size=76, rot=-4)
    elif i == 5:
        storm_bg(img, t, 2, flash_=False)
        funnel(img, 150, 500, 1250, 200, 24, t, a=200, col=(100, 104, 108))
        k = clamp((u - 0.3) / 3.0)
        x0, x1 = 180, 900
        fx = x0 + (x1 - x0) * k; fy = 1170 - 650 * math.sin(k * math.pi)
        # trayectoria
        pts = [(P(x0 + (x1 - x0) * f), P(1170 - 650 * math.sin(f * math.pi))) for f in np.linspace(0, k, 30)]
        if len(pts) > 1: d.line(pts, fill=(255, 255, 255, 170), width=I(6))
        figure(img, fx, fy, 0.34, rot=-540 * k if k < 1 else 0, col=BLUE, arms=1.0 if k < 1 else 0.6, legs=0.6, wave=k >= 1, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 1.0:
            d.line([P(x0), P(1235), P(x0 + (x1 - x0) * k), P(1235)], fill=YEL + (255,), width=I(8))
            counter(d, lambda v: f"{int(v)} M", 540, 1300 - 40, t, st(5) + 1.0, 2.3, 70, YEL, 398)
        pill(img, 540, 340, "2006 · JOVEN DE 19 AÑOS", 46, t, st(5) + 0.2, face=YEL)
        if u > 4.0: stamp(img, "¡SOBREVIVIÓ!", 540, 520, t, st(5) + 4.0, size=90, face=GREEN, rot=5)
    elif i == 6:
        storm_bg(img, t, 0)
        funnel(img, 820, 480, 1240, 160, 18, t, a=210)
        figure(img, 360, 1170, 0.46, col=BLUE, arms=0.5, wave=True, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 380, "¿SALDRÍAS A VERLO?", 60, t, st(6) + 0.3, face=YEL)
        share_plane(img, t, st(6) + 1.4, y=640)
        if t > en(6) - 2.0: pill(img, 540, 1320, "SÍGUEME · PARTE 2", 60, t, en(6) - 2.0, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.8, st(2) + 3.8, st(4) + 3.6, st(5) + 4.0]
