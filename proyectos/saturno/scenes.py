# SATURNO — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: azul medianoche + oro/ámbar + crema (distinta al reel de cristales)
GOLD = (255, 196, 90); CREAM = (250, 232, 190); AMBER = (255, 150, 60); TEAL = (90, 220, 210); NAVY = (8, 12, 34)

def _sat_tex(w=512, h=256, seed=21):
    r = np.random.RandomState(seed)
    lat = np.linspace(-1, 1, h)[:, None] + np.zeros((1, w))
    n = r.rand(h // 4, w // 32)
    n = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    band = 0.5 + 0.5 * np.sin(lat * 26 + 0.4 * np.sin(lat * 7)) * np.cos(lat * 3)
    base = np.array([226, 196, 140.0]); dark = np.array([178, 130, 78.0]); light = np.array([248, 228, 186.0])
    f = (band * 0.75 + n * 0.25)[..., None]
    col = dark * (1 - f) + light * f
    pole = np.clip((np.abs(lat) - 0.78) / 0.2, 0, 1)[..., None]
    col = col * (1 - pole * 0.6) + np.array([120, 150, 170.0]) * pole * 0.6
    return np.clip(col * 0.55 + base * 0.45 * (0.8 + 0.4 * f), 0, 255)
TEX["saturn"] = _sat_tex()

def bg(img, t, warm=0.0):
    Wp, Hp = W * K, H * K
    key = ("satbg", round(warm, 2))
    if key not in _SKY:
        y = np.linspace(0, 1, Hp // 4)[:, None]; x = np.linspace(-1, 1, Wp // 4)[None, :]
        top = np.array([3, 5, 18.0]); mid = np.array([14, 18, 52.0]); bot = np.array([70 + 60 * warm, 38 + 20 * warm, 30.0])
        f = np.clip(y / 0.6, 0, 1); arr = top * (1 - f)[..., None] + mid * f[..., None]
        hz = np.clip((y - 0.55) / 0.45, 0, 1) ** 1.6
        arr = arr * (1 - hz)[..., None] + bot * hz[..., None] + 0 * x[..., None]
        g = np.exp(-((x * 1.1) ** 2 + ((y - 0.45) * 2.2) ** 2))[..., None]
        arr = arr + g * np.array([40, 26, 10.0]) * (0.6 + warm)
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((Wp, Hp), Image.BICUBIC).convert("RGBA")
        r = np.random.RandomState(77); sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sl)
        for k in range(360):
            sx, sy = r.rand() * Wp, r.rand() * Hp * 0.8; m = r.rand() ** 4; rad = 1.2 + 4 * m
            d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=[(255, 255, 255), (255, 230, 190), (200, 215, 255)][k % 3] + (int(90 + 160 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _SKY[key] = im
    img.paste(_SKY[key], (0, 0))
    d = ImageDraw.Draw(img, "RGBA"); r2 = np.random.RandomState(8)
    for k in range(14):
        x, y = r2.rand() * W, 250 + r2.rand() * 1000; a = int(140 + 110 * math.sin(t * 2.3 + k * 1.9))
        d.ellipse([P(x - 2.5), P(y - 2.5), P(x + 2.5), P(y + 2.5)], fill=(255, 235, 200, a))

RINGS = [(1.24, 1.52, (150, 130, 100), 120), (1.52, 1.95, (236, 214, 170), 235), (1.95, 2.03, None, 0), (2.03, 2.27, (205, 182, 140), 215)]
def _ring_layers(R, inc):
    S2 = int(P(R * 2.4)); c = S2 / 2
    lay = Image.new("RGBA", (S2 * 2, S2), (0, 0, 0, 0)); cx = S2; cy = S2 / 2
    d = ImageDraw.Draw(lay)
    ry = max(0.006, inc)
    for a0, a1, col, al in reversed(RINGS):
        rx, ryy = P(R * a1), max(P(R * a1 * ry), 1.5)
        if col: d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], fill=col + (al,))
        else: d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], fill=(0, 0, 0, 0))
    # finas líneas de detalle
    for k in range(18):
        a = 1.3 + k * 0.055
        rx, ryy = P(R * a), max(P(R * a * ry), 1)
        d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], outline=(255, 245, 220, 40 if k % 2 else 22), width=max(1, I(1.2)))
    rx, ryy = P(R * 1.22), max(P(R * 1.22 * ry), 1)
    d.ellipse([cx - rx, cy - ryy, cx + rx, cy + ryy], fill=(0, 0, 0, 0))
    back = lay.copy(); ImageDraw.Draw(back).rectangle([0, cy, lay.width, lay.height], fill=(0, 0, 0, 0))
    front = lay.copy(); ImageDraw.Draw(front).rectangle([0, 0, lay.width, cy], fill=(0, 0, 0, 0))
    # sombra del planeta sobre el anillo trasero
    return back, front

def saturn(img, cx, cy, R, rot, tilt=-14, inc=0.36, alpha=1.0):
    back, front = _ring_layers(R, inc)
    def put(l):
        if alpha < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
        l = l.rotate(-tilt, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(l, (int(P(cx) - l.width / 2), int(P(cy) - l.height / 2)))
    put(back)
    put_sphere(img, cx, cy, R, rot, kind="saturn", light=(-0.6, -0.4, 0.7), atmo=(255, 210, 140))
    put(front)

def bar(img, y, label, txt, frac, col, t, t0):
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA"); f = eo(clamp((t - t0) / 1.0))
    text(d, (110, y - 74), label, 56, WHITE, anchor="lm")
    d.rounded_rectangle([P(110), P(y - 32), P(970), P(y + 40)], P(36), fill=(10, 10, 24, 255), outline=(255, 255, 255, 80), width=I(3))
    d.rounded_rectangle([P(110), P(y - 32), P(110 + 860 * max(0.06, frac * f)), P(y + 40)], P(36), fill=col + (255,))
    text(d, (970, y - 74), txt, 56, col, anchor="rm")

def clock(d, x, y, r, ang):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(250, 244, 230, 255), outline=GOLD + (255,), width=I(10))
    for k in range(12):
        a = k * math.pi / 6
        d.line([P(x + 0.78 * r * math.sin(a)), P(y - 0.78 * r * math.cos(a)), P(x + 0.9 * r * math.sin(a)), P(y - 0.9 * r * math.cos(a))], fill=INK + (255,), width=I(6))
    d.line([P(x), P(y), P(x + 0.5 * r * math.sin(ang / 12)), P(y - 0.5 * r * math.cos(ang / 12))], fill=INK + (255,), width=I(12))
    d.line([P(x), P(y), P(x + 0.78 * r * math.sin(ang)), P(y - 0.78 * r * math.cos(ang))], fill=RED + (255,), width=I(7))
    d.ellipse([P(x - 12), P(y - 12), P(x + 12), P(y + 12)], fill=INK + (255,))

def hexagon(d, x, y, r, rot, col, w=10, fill=None):
    pts = [(P(x + r * math.cos(rot + k * math.pi / 3)), P(y + r * math.sin(rot + k * math.pi / 3))) for k in range(6)]
    if fill: d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=col, width=I(w), joint="curve")

def duck(d, x, y, s):
    d.ellipse([P(x - 40 * s), P(y - 22 * s), P(x + 40 * s), P(y + 22 * s)], fill=(255, 214, 40, 255))
    d.ellipse([P(x + 6 * s), P(y - 56 * s), P(x + 46 * s), P(y - 16 * s)], fill=(255, 214, 40, 255))
    d.polygon([(P(x + 44 * s), P(y - 40 * s)), (P(x + 66 * s), P(y - 34 * s)), (P(x + 44 * s), P(y - 28 * s))], fill=(255, 130, 30, 255))
    d.ellipse([P(x + 26 * s), P(y - 46 * s), P(x + 34 * s), P(y - 38 * s)], fill=INK + (255,))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        bg(img, t, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 880, 300, (255, 170, 70), 60)
        s = 1.0 + 0.05 * eo(clamp(t / 2.5))
        saturn(img, 540, 880, 200 * s, t * 0.35, tilt=-16 + 4 * eo(clamp(t / 3)))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "5 DATOS DE SATURNO", 80, YEL, stroke=8)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.25, face=AMBER, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡Y SON REALES!", 540, 1270, t, en(0) - 0.8, size=78, rot=-5)
    elif i == 1:
        bg(img, t, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(5):
            a0 = (t * 260 + k * 72) % 360
            d.arc([P(260 - 250), P(760 - 70), P(260 + 250), P(760 + 70)], a0, a0 + 40, fill=(255, 220, 150, 120), width=I(5))
        saturn(img, 310, 760, 118, t * 3.2, tilt=-12, inc=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        clock(d, 810, 760, 150, t * 9)
        text(d, (810, 960), "UN DÍA", 50, CREAM)
        bar(img, 1130, "TIERRA", "24 H", 1.0, TEAL, t, st(1) + 0.6)
        bar(img, 1300, "SATURNO", "<11 H", 0.44, GOLD, t, st(1) + 1.3)
        num_badge(img, 1, t, st(1) - 0.1)
        if u > en(1) - st(1) - 1.0: stamp(img, "¡GIRA RAPIDÍSIMO!", 540, 560, t, en(1) - 1.0, size=64, rot=-4)
    elif i == 2:
        bg(img, t, 0.2)
        d = ImageDraw.Draw(img, "RGBA")
        sink = 0.9 * (1 - eo(clamp((u - 0.3) / 1.6)))
        bob = 10 * math.sin(t * 2.4)
        wy = 1010
        # bañera
        d.rounded_rectangle([P(90), P(880), P(990), P(1330)], P(120), fill=(236, 240, 248, 255))
        d.rounded_rectangle([P(120), P(905), P(960), P(1305)], P(100), fill=(70, 150, 220, 255))
        for fx in (210, 870): d.rounded_rectangle([P(fx - 28), P(1320), P(fx + 28), P(1372)], P(14), fill=(200, 205, 215, 255))
        # Saturno flotando
        cy = wy - 40 + 200 * sink + bob
        saturn(img, 540, cy, 140, t * 0.6, tilt=-10, inc=0.32)
        # agua delante (semitransparente)
        wl = layer(); dw = ImageDraw.Draw(wl, "RGBA")
        pts = [(P(x), P(wy + 8 * math.sin(x / 50 + t * 3))) for x in range(122, 960, 10)]
        dw.polygon(pts + [(P(958), P(1290)), (P(122), P(1290))], fill=(80, 170, 240, 150))
        dw.line(pts, fill=(220, 245, 255, 230), width=I(6))
        img.alpha_composite(wl)
        d = ImageDraw.Draw(img, "RGBA")
        duck(d, 860, wy - 6 + 6 * math.sin(t * 3 + 1), 1.0)
        for k in range(10):
            bx = 180 + (k * 83) % 720; by = 1180 - ((t * 60 + k * 47) % 160)
            d.ellipse([P(bx - 8), P(by - 8), P(bx + 8), P(by + 8)], outline=(230, 250, 255, 200), width=I(3))
        pill(img, 540, 600, "MENOS DENSO QUE EL AGUA", 50, t, st(2) + 0.8, face=TEAL)
        num_badge(img, 2, t, st(2) - 0.1)
        if u > en(2) - st(2) - 1.0: stamp(img, "¡FLOTA!", 540, 760, t, en(2) - 1.0, size=96, rot=5)
    elif i == 3:
        bg(img, t, 0.3)
        k = eo(clamp((u - 3.0) / 1.0))
        inc = 0.36 * (1 - k) + 0.012 * k
        tilt = -8 * (1 - k)
        saturn(img, 540, 860, 200, t * 0.4, tilt=tilt, inc=inc)
        d = ImageDraw.Draw(img, "RGBA")
        if u < 3.0:
            a = clamp((u - 0.3) / 0.4) * 255
            x0, x1, y = 540 - 2.27 * 200, 540 + 2.27 * 200, 1130
            d.line([P(x0), P(y), P(x1), P(y)], fill=GOLD + (int(a),), width=I(6))
            for xx, sgn in ((x0, 1), (x1, -1)):
                d.polygon([(P(xx), P(y)), (P(xx + 30 * sgn), P(y - 18)), (P(xx + 30 * sgn), P(y + 18))], fill=GOLD + (int(a),))
            counter(d, lambda v: f"{int(v):,} KM".replace(",", ","), 540, 1220, t, st(3) + 0.4, 1.6, 92, YEL, 282000)
        else:
            if k > 0.5:
                ll = layer(); dl = ImageDraw.Draw(ll, "RGBA")
                dl.line([P(540 - 454), P(860), P(540 + 454), P(860)], fill=(255, 240, 200, int(255 * k)), width=I(5))
                img.alpha_composite(ll.filter(ImageFilter.GaussianBlur(P(5)))); img.alpha_composite(ll)
                d = ImageDraw.Draw(img, "RGBA")
                for xx in (540 - 454, 540 + 454): glow(d, xx, 860, 18, (255, 220, 150), int(140 * k))
            pill(img, 540, 1160, "GROSOR: ~10 METROS", 60, t, st(3) + 3.4, face=RED, fg=WHITE)
            if u > 4.4: text(d, (540, 1290), "¡COMO UN EDIFICIO DE 3 PISOS!", 50, CREAM)
        num_badge(img, 3, t, st(3) - 0.1)
    elif i == 4:
        bg(img, t, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 540, 840
        glow(d, cx, cy, 360, (255, 190, 110), 50)
        for k, (rr, col) in enumerate(((410, (176, 132, 82)), (360, (214, 180, 126)), (300, (190, 150, 98)), (240, (120, 140, 150)), (180, (90, 120, 140)))):
            d.ellipse([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)], fill=col + (255,))
        rot = t * 0.15
        hexagon(d, cx, cy, 290, rot, (40, 90, 120, 255), 30, fill=(70, 110, 130, 255))
        glow(d, cx, cy, 60, (200, 230, 255), 80)
        hl = layer(); dh = ImageDraw.Draw(hl, "RGBA")
        hexagon(dh, cx, cy, 290, rot, TEAL + (230,), 12)
        img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(P(6)))); img.alpha_composite(hl)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 2.0:
            a = eo(clamp((u - 2.0) / 0.5))
            Re = 120 * a
            if Re > 4:
                put_sphere(img, cx - 128, cy, Re, t * 0.3, kind="earth")
                put_sphere(img, cx + 128, cy, Re, t * 0.3 + 2, kind="earth")
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 1330, "30,000 KM DE ANCHO", 54, t, st(4) + 0.8, face=TEAL)
        num_badge(img, 4, t, st(4) - 0.1)
        if u > en(4) - st(4) - 1.2: stamp(img, "¡CABEN 2 TIERRAS!", 540, 590, t, en(4) - 1.2, size=64, rot=-5)
    elif i == 5:
        bg(img, t, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        n = int(274 * eo(clamp((u - 0.3) / 2.6)))
        r = np.random.RandomState(4)
        back_l = layer(); db = ImageDraw.Draw(back_l, "RGBA"); front_l = layer(); df = ImageDraw.Draw(front_l, "RGBA")
        for k in range(274):
            a = r.rand() * 6.283 + t * (0.2 + 0.6 * r.rand()); rr = 270 + 230 * r.rand(); inc = 0.25 + 0.2 * r.rand()
            if k >= n: continue
            x = 540 + rr * math.cos(a); y = 860 + rr * inc * math.sin(a) - 0.12 * rr * math.cos(a)
            s = 3 + 5 * r.rand() ** 2
            dd = df if math.sin(a) > 0 else db
            dd.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)], fill=(235, 225, 210, 255))
        img.alpha_composite(back_l)
        saturn(img, 540, 860, 150, t * 0.5, tilt=-12, inc=0.34)
        img.alpha_composite(front_l)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)} LUNAS", 540, 1230, t, st(5) + 0.3, 2.6, 104, YEL, 274)
        if u > 3.0: pill(img, 540, 590, "MÁS QUE TODOS LOS DEMÁS JUNTOS", 44, t, st(5) + 3.0, face=GOLD)
        num_badge(img, 5, t, st(5) - 0.1)
    elif i == 6:
        bg(img, t, 0.6)
        saturn(img, 540, 1140, 175, t * 0.3, tilt=-14)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 360), "¿CUÁL NO SABÍAS?", 92, YEL, stroke=9)
        text(d, (540, 470), "DIME EL NÚMERO", 66, WHITE, stroke=7)
        for k in range(5):
            a = back((t - st(6) - 0.3 - k * 0.15) / 0.35)
            if a <= 0.01: continue
            x = 180 + k * 180; y = 680
            lay = layer(); dl = ImageDraw.Draw(lay)
            pulse = 1 + 0.06 * math.sin(t * 6 + k)
            glow(dl, x, y, 70, GOLD, 90)
            dl.ellipse([P(x - 70), P(y - 70), P(x + 70), P(y + 70)], fill=GOLD + (255,), outline=WHITE + (255,), width=I(6))
            dl.text((P(x), P(y + 2)), str(k + 1), font=F(BLACK, 96), fill=INK + (255,), anchor="mm")
            place(img, lay, x, y, a * pulse)
        labels = ["DÍA <11 H", "FLOTA", "ANILLOS", "HEXÁGONO", "274 LUNAS"]
        d = ImageDraw.Draw(img, "RGBA")
        for k, s in enumerate(labels):
            if t > st(6) + 0.5 + k * 0.15: text(d, (180 + k * 180, 790), s, 28, CREAM, stroke=4)
        if t > en(6) - 1.5: pill(img, 540, 900, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=AMBER, fg=INK)

IMPACT_LIST = [en(0) - 0.8, en(1) - 1.0, en(2) - 1.0, st(3) + 3.0, en(4) - 1.2, st(5) + 3.0]
