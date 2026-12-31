# MAGNETAR — "Supongamos que…" Parte 2 de la serie estrellas de neutrones (corre dentro de engine/viral.py)
# Paleta: nebulosa verde esmeralda / turquesa profundo, magnetar blanco-magenta, líneas de campo magenta, acentos dorados
MAG = (255, 60, 200); PINK = (255, 150, 230); EMER = (40, 230, 160); GOLD = (255, 205, 70)
ICE = (230, 255, 245); HOT = (255, 70, 90); DEEP = (2, 12, 12)

def _mtex(w=512, h=256):
    r = np.random.RandomState(9)
    n = np.asarray(Image.fromarray((r.rand(16, 32) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    n2 = np.asarray(Image.fromarray((r.rand(64, 128) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    col = np.stack([235 + 20 * n, 150 + 60 * n + 30 * n2, 225 + 30 * n2], -1)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for (cx, cy) in ((w * 0.3, h * 0.12), (w * 0.8, h * 0.88)):
        g = np.exp(-(((xx - cx) / (w * 0.06)) ** 2 + ((yy - cy) / (h * 0.09)) ** 2))
        col = col * (1 - g[..., None]) + np.array([255, 255, 255.0]) * g[..., None]
    return np.clip(col, 0, 255)
TEX["magnetar"] = _mtex()

_VB = {}
def void(img, seed=1, dark=0.0):
    if seed not in _VB:
        w, h = 270, 480
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        arr = np.zeros((h, w, 3)) + np.array(DEEP, float)
        r = np.random.RandomState(70 + seed)
        cols = [(10, 110, 90), (10, 70, 110), (70, 20, 90)]
        for k in range(5):
            cx, cy = r.rand() * w, r.rand() * h; rr = 40 + r.rand() * 90
            g = np.exp(-(((xx - cx) ** 2 + ((yy - cy) * 0.7) ** 2) / (rr ** 2)))
            arr += g[..., None] * np.array(cols[k % 3], float) * (0.45 + 0.4 * r.rand())
        n = np.asarray(Image.fromarray((r.rand(30, 17) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        arr *= (0.65 + 0.6 * n)[..., None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(sl)
        for k in range(360):
            sx, sy = r.rand() * W * K, r.rand() * H * K; m = r.rand() ** 5; rad = 1.2 + 5 * m
            tint = [(255, 255, 255), (200, 255, 235), (255, 210, 240)][k % 3]
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (int(80 + 170 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _VB[seed] = im
    img.paste(_VB[seed], (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))

def field_lines(img, cx, cy, R, t, n=5, a=170, col=MAG, tilt=0.0, w=5):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    ct, stt = math.cos(tilt), math.sin(tilt)
    for k in range(1, n + 1):
        s = R * (1.3 + k * 0.6)
        for side in (1, -1):
            pts = []
            for j in range(49):
                th = -math.pi / 2 + math.pi * j / 48
                rr = s * math.cos(th) ** 2
                x, y = side * rr * math.cos(th), rr * math.sin(th)
                pts.append((P(cx + x * ct - y * stt), P(cy + x * stt + y * ct)))
            al = int(a * (1 - k * 0.12) * (0.65 + 0.35 * math.sin(t * 4 + k * 1.3)))
            d.line(pts, fill=col + (max(0, al),), width=I(w))
    blur = lay.filter(ImageFilter.GaussianBlur(P(5)))
    img.alpha_composite(blur); img.alpha_composite(lay)

def mstar(img, cx, cy, R, t, lines=True, n=5, tilt=0.0):
    if lines: field_lines(img, cx, cy, R, t, n=n, tilt=tilt)
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, cx, cy, R * 2.3, MAG, 80)
    glow(d, cx, cy, R * 1.4, PINK, 150)
    put_sphere(img, cx, cy, R, t * 2.0, "magnetar", light=(-0.3, -0.3, 0.9), atmo=(255, 140, 230))

def card(img, x, y, s, rot, t, broken=0.0, col=(40, 120, 230)):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    w, h = 170 * s, 108 * s
    d.rounded_rectangle([P(x - w), P(y - h), P(x + w), P(y + h)], P(18 * s), fill=col + (255,), outline=(255, 255, 255, 230), width=I(4))
    d.rectangle([P(x - w), P(y - h * 0.55), P(x + w), P(y - h * 0.25)], fill=(15, 15, 25, 255))
    d.rounded_rectangle([P(x - w * 0.75), P(y - h * 0.05), P(x - w * 0.42), P(y + h * 0.35)], P(6), fill=GOLD + (255,))
    for k in range(4):
        d.rectangle([P(x - w * 0.75 + k * w * 0.38), P(y + h * 0.55), P(x - w * 0.5 + k * w * 0.38), P(y + h * 0.7)], fill=(230, 240, 255, 220))
    if broken > 0:
        r = np.random.RandomState(int(t * 15) % 50)
        for k in range(int(10 * broken)):
            yy = y - h + r.rand() * 2 * h
            d.rectangle([P(x - w), P(yy), P(x + w), P(yy + 6 * s)], fill=(MAG if k % 2 else ICE) + (int(200 * broken),))
        d.line([P(x - w * 0.8), P(y - h * 0.8), P(x + w * 0.8), P(y + h * 0.8)], fill=HOT + (int(255 * broken),), width=I(14 * s))
        d.line([P(x - w * 0.8), P(y + h * 0.8), P(x + w * 0.8), P(y - h * 0.8)], fill=HOT + (int(255 * broken),), width=I(14 * s))
    place(img, lay, x, y, 1.0, rot)

def atom(d, x, y, r, stretch, t, col=EMER):
    glow(d, x, y, r * 0.35, GOLD, 200)
    d.ellipse([P(x - r * 0.18), P(y - r * 0.18), P(x + r * 0.18), P(y + r * 0.18)], fill=GOLD + (255,))
    rx, ry = r * (1 - 0.75 * stretch), r * (1 + 0.9 * stretch)
    for k in range(3):
        a0 = k * math.pi / 3 * (1 - stretch)
        pts = []
        for j in range(41):
            th = 2 * math.pi * j / 40
            ex, ey = rx * math.cos(th), ry * 0.38 * math.sin(th) * (1 - stretch) + ry * math.sin(th) * stretch * 0.95
            pts.append((P(x + ex * math.cos(a0) - ey * math.sin(a0)), P(y + ex * math.sin(a0) + ey * math.cos(a0))))
        d.line(pts, fill=col + (230,), width=I(5))
        th = t * 5 + k * 2.1
        ex, ey = rx * math.cos(th), ry * 0.38 * math.sin(th) * (1 - stretch) + ry * math.sin(th) * stretch * 0.95
        px, py = x + ex * math.cos(a0) - ey * math.sin(a0), y + ex * math.sin(a0) + ey * math.cos(a0)
        glow(d, px, py, 14, ICE, 200)
        d.ellipse([P(px - 9), P(py - 9), P(px + 9), P(py + 9)], fill=ICE + (255,))

def galaxy(img, cx, cy, R, t):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(5)
    for k in range(900):
        arm = k % 2; f = r.rand() ** 0.7
        th = f * 4.2 + arm * math.pi + t * 0.05 + r.randn() * 0.18
        rr = f * R
        x, y = cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.45
        s = 2 + 3 * r.rand()
        c = (200, 255, 235) if r.rand() > 0.3 else (255, 200, 240)
        d.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)], fill=c + (int(120 + 120 * (1 - f)),))
    blur = lay.filter(ImageFilter.GaussianBlur(P(3)))
    img.alpha_composite(blur); img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, cx, cy, R * 0.25, (255, 240, 200), 160)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        void(img, 1)
        mstar(img, 540, 820, 150 + 10 * math.sin(t * 6), t, n=6)
        # astronauta arrastrado hacia el imán
        k = eo(clamp(u / 2.6))
        ax, ay = 900 - 140 * k + 10 * math.sin(t * 9), 1130 - 90 * k
        astronaut(img, ax, ay, 0.34, rot=-35 - 20 * k + 6 * math.sin(t * 7), arms=1.0, legs=0.8)
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(4):  # chispas magnéticas
            an = t * 3 + j * 1.57; rr = 260 + 30 * math.sin(t * 5 + j)
            glow(d, 540 + math.cos(an) * rr, 820 + math.sin(an) * rr * 0.6, 16, PINK, 220)
        text(d, (540, 320), "SUPONGAMOS QUE…", 82, EMER, stroke=8)
        pill(img, 540, 435, "PARTE 2 · MAGNETAR", 46, t, 0.15, face=GOLD)
        stamp(img, "¡EL IMÁN MÁS FUERTE!", 540, 1250, t, en(0) - 0.8, size=74, face=MAG)
    elif i == 1:
        void(img, 2)
        k = eo(clamp((u - 0.3) / 2.2))
        # Tierra con su campo débil, a la izquierda
        field_lines(img, 250, 820, 70, t, n=3, a=150, col=EMER, w=4)
        put_sphere(img, 250, 820, 70, t * 0.3, "earth")
        mstar(img, 760, 820, 90 + 40 * k, t, n=int(3 + 3 * k), tilt=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (250, 1000), "TIERRA", 44, EMER, stroke=5)
        text(d, (760, 1050), "MAGNETAR", 44, PINK, stroke=5)
        counter(d, lambda v: f"×{int(v):,}", 540, 360, t, st(1) + 0.3, 2.4, 76, GOLD, 1000000000000)
        pill(img, 540, 1160, "CAMPO MAGNÉTICO", 52, t, st(1) + 0.4, face=EMER)
        stamp(img, "¡1 BILLÓN DE VECES!", 540, 1290, t, st(1) + 3.0, size=76, face=MAG)
    elif i == 2:
        void(img, 3)
        put_sphere(img, 220, 640, 85, t * 0.3, "earth")
        put_sphere(img, 870, 640, 38, t * 0.2, "moon")
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(220), P(760), P(870), P(760)], fill=ICE + (180,), width=I(4))
        d.line([P(545), P(735), P(545), P(785)], fill=GOLD + (255,), width=I(6))
        text(d, (545, 810), "½ DISTANCIA A LA LUNA", 36, GOLD, stroke=5)
        km = eo(clamp((u - 0.2) / 0.6))
        mx = 545
        mstar(img, mx, 640, 34 * km + 1, t, n=4)
        bk = clamp((u - 2.2) / 0.6)
        r = np.random.RandomState(4)
        for j in range(6):
            x = 200 + (j % 3) * 340; y = 990 + (j // 3) * 190
            sh = bk * 8 * math.sin(t * 30 + j)
            card(img, x + sh, y, 0.68, -8 + 16 * r.rand() + bk * 10 * math.sin(t * 6 + j), t, broken=bk,
                 col=[(40, 120, 230), (30, 170, 120), (180, 60, 160)][j % 3])
        pill(img, 540, 400, "TODAS LAS TARJETAS", 56, t, st(2) + 0.2, face=EMER)
        stamp(img, "¡BORRADAS!", 540, 1300, t, st(2) + 2.8, size=92, face=MAG)
    elif i == 3:
        void(img, 4)
        mstar(img, 540, 1260, 240, t, n=3)
        d = ImageDraw.Draw(img, "RGBA")
        s = eo(clamp((u - 0.6) / 2.2))
        for j, (x, y) in enumerate(((280, 760), (540, 700), (800, 760))):
            atom(d, x, y, 105, s, t + j)
        counter(d, lambda v: f"{int(1000 + 9000 * (1 - v)):,} KM", 540, 400, t, st(3) + 0.1, 1.2, 84, GOLD, 1.0)
        pill(img, 540, 510, "TUS ÁTOMOS", 52, t, st(3) + 0.4, face=EMER)
        stamp(img, "¡DEFORMADOS!", 540, 1000, t, st(3) + 2.7, size=92, face=MAG)
    elif i == 4:
        void(img, 5)
        fl = u - 1.0
        if fl < 0:
            mstar(img, 540, 800, 110 + 6 * math.sin(t * 20), t, n=5)
        else:
            rad = 120 + 700 * eo(clamp(fl / 0.5))
            fade = 1 - 0.55 * clamp((fl - 0.5) / 2.0)
            glow(d, 540, 800, rad, MAG, int(220 * fade))
            glow(d, 540, 800, rad * 0.55, (255, 245, 255), int(255 * fade))
            for j in range(20):
                an = 2 * math.pi * j / 20 + 0.1
                d.line([P(540), P(800), P(540 + math.cos(an) * rad), P(800 + math.sin(an) * rad)], fill=(255, 230, 250, int(150 * fade)), width=I(6))
            mstar(img, 540, 800, 110, t, lines=False)
            d = ImageDraw.Draw(img, "RGBA")
        timechip(img, "0.2 SEGUNDOS", t, st(4) + 0.9, y=410, col=MAG)
        if u > 2.6:
            put_sphere(img, 220, 1120, 60, t * 0.3, "sun", atmo=(255, 170, 60))
            d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"= SOL {int(v):,} AÑOS", 600, 1120, t, st(4) + 2.6, 1.6, 58, GOLD, 250000)
        stamp(img, "¡SUPERERUPCIÓN!", 540, 1290, t, st(4) + 1.05, size=84, face=HOT)
    elif i == 5:
        void(img, 6)
        galaxy(img, 540, 780, 470, t)
        d = ImageDraw.Draw(img, "RGBA")
        sx, sy = 170, 860; ex, ey = 870, 700
        glow(d, sx, sy, 30 + 8 * math.sin(t * 12), MAG, 255)
        k = clamp((u - 0.5) / 2.0)
        px, py = sx + (ex - sx) * k, sy + (ey - sy) * k
        for j in range(8):
            kk = max(0, k - j * 0.03)
            glow(d, sx + (ex - sx) * kk, sy + (ey - sy) * kk, 22 - j * 2, PINK, 220 - j * 25)
        put_sphere(img, ex, ey, 46, t * 0.3, "earth", atmo=(255, 120, 220) if k >= 1 else (90, 170, 255))
        d = ImageDraw.Draw(img, "RGBA")
        if k >= 1:
            glow(d, ex, ey, 80 + 10 * math.sin(t * 10), MAG, 150)
        pill(img, 540, 400, "50,000 AÑOS LUZ", 58, t, st(5) + 0.2, face=EMER)
        if k >= 1: timechip(img, "5 MINUTOS", t, st(5) + 2.6, y=1130, col=MAG)
        stamp(img, "¡LLEGÓ A LA TIERRA!", 540, 1290, t, st(5) + 2.8, size=76, face=HOT)
    elif i == 6:
        void(img, 7)
        mstar(img, 540, 1000, 120, t, n=5)
        d = ImageDraw.Draw(img, "RGBA")
        # regla de distancia con un astronauta que se acerca
        d.line([P(120), P(720), P(960), P(720)], fill=ICE + (200,), width=I(5))
        for j in range(8):
            x = 120 + j * 120
            d.line([P(x), P(700), P(x), P(740)], fill=ICE + (220,), width=I(5))
        astronaut(img, 860 - 120 * math.sin(u * 1.2) ** 2, 640, 0.22, rot=-10, arms=0.4, legs=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 800), "? KM", 96, GOLD, stroke=8)
        pill(img, 540, 380, "¿A CUÁNTOS KM", 60, t, st(6) + 0.1, face=EMER)
        pill(img, 540, 495, "TE ACERCARÍAS? DIME EL NÚMERO", 42, t, st(6) + 0.5, face=GOLD)
        if t > en(6) - 1.5: pill(img, 540, 1290, "SÍGUEME · PARTE 3", 60, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.0, st(2) + 2.8, st(3) + 2.7, st(4) + 1.05, st(5) + 2.8, en(6) - 1.5]
