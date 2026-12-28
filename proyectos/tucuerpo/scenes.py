# TU CUERPO — "5 datos que parecen mentira" (se ejecuta dentro de engine/viral.py)
# Paleta: plano anatómico — azul cobalto con cuadrícula de laboratorio, crema, coral sangre y lima
# (distinta del vino-oro de anonuevo y del abismo aguamarina de urano)
COB0 = (6, 16, 52); COB1 = (22, 64, 160); GRID = (120, 170, 255)
CREAM = (255, 244, 225); CORAL = (255, 86, 96); CORAL2 = (255, 150, 140); LIME = (190, 255, 90); SKY = (140, 210, 255)

_BP = {}
def blueprint(img, t, hue=0.0, seed=1):
    key = round(hue, 2)
    if key not in _BP:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        c0 = np.array(COB0, float); c1 = np.array(COB1, float) * (1 - hue) + np.array((90, 20, 70.0)) * hue
        g = np.exp(-((x * 0.9) ** 2 + ((y - 0.45) * 1.7) ** 2))[..., None]
        arr = c0 * (1 - g) + c1 * g
        base = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
        for gx in range(0, W + 1, 60):
            d.line([P(gx), 0, P(gx), P(H)], fill=GRID + ((38 if gx % 240 else 70),), width=I(1.5 if gx % 240 else 2.5))
        for gy in range(0, H + 1, 60):
            d.line([0, P(gy), P(W), P(gy)], fill=GRID + ((38 if gy % 240 else 70),), width=I(1.5 if gy % 240 else 2.5))
        base.alpha_composite(lay)
        _BP[key] = base
    img.paste(_BP[key], (0, 0))
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); d._tmp = True
    sy = 240 + (t * 260) % 1120
    for k in range(6):
        d.line([0, P(sy - k * 6), P(W), P(sy - k * 6)], fill=SKY + (60 - k * 10,), width=I(3))
    r = np.random.RandomState(seed)
    for k in range(18):
        x0, y0, s = r.rand() * W, r.rand() * H, 0.5 + r.rand()
        yy = (y0 - t * 22 * s) % (H + 100) - 50
        rr = 8 + 14 * s
        d.ellipse([P(x0 - rr), P(yy - rr), P(x0 + rr), P(yy + rr)], outline=SKY + (70,), width=I(2))
    img.alpha_composite(lay)

def body(img, x, y, s, t, col=CREAM, pulse=True):
    """silueta anatómica con venas coral que laten"""
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA"); d._tmp = True
    glow(d, x, y, 300 * s, SKY, 50)
    w = I(10 * s)
    d.ellipse([P(x - 70 * s), P(y - 430 * s), P(x + 70 * s), P(y - 280 * s)], outline=col + (255,), width=w, fill=(20, 50, 130, 200))
    d.rounded_rectangle([P(x - 130 * s), P(y - 270 * s), P(x + 130 * s), P(y + 60 * s)], P(70 * s), outline=col + (255,), width=w, fill=(20, 50, 130, 200))
    for sx in (-1, 1):
        d.line([P(x + sx * 125 * s), P(y - 230 * s), P(x + sx * 205 * s), P(y - 20 * s), P(x + sx * 225 * s), P(y + 150 * s)], fill=col + (255,), width=I(46 * s), joint="curve")
        d.line([P(x + sx * 60 * s), P(y + 40 * s), P(x + sx * 85 * s), P(y + 290 * s), P(x + sx * 95 * s), P(y + 470 * s)], fill=col + (255,), width=I(58 * s), joint="curve")
    for sx in (-1, 1):
        d.line([P(x + sx * 125 * s), P(y - 230 * s), P(x + sx * 205 * s), P(y - 20 * s), P(x + sx * 225 * s), P(y + 150 * s)], fill=(20, 50, 130, 255), width=I(30 * s), joint="curve")
        d.line([P(x + sx * 60 * s), P(y + 40 * s), P(x + sx * 85 * s), P(y + 290 * s), P(x + sx * 95 * s), P(y + 470 * s)], fill=(20, 50, 130, 255), width=I(40 * s), joint="curve")
    # venas
    pr = 0.5 + 0.5 * math.sin(t * 7.5)
    vc = CORAL + (int(170 + 85 * pr) if pulse else 230,)
    hx, hy = x - 30 * s, y - 160 * s
    paths = [[(hx, hy), (x - 10 * s, y - 330 * s), (x, y - 380 * s)],
             [(hx, hy), (x - 170 * s, y - 210 * s), (x - 205 * s, y - 20 * s), (x - 222 * s, y + 140 * s)],
             [(hx, hy), (x + 170 * s, y - 210 * s), (x + 205 * s, y - 20 * s), (x + 222 * s, y + 140 * s)],
             [(hx, hy), (x - 20 * s, y + 40 * s), (x - 80 * s, y + 290 * s), (x - 93 * s, y + 460 * s)],
             [(hx, hy), (x + 20 * s, y + 40 * s), (x + 80 * s, y + 290 * s), (x + 93 * s, y + 460 * s)]]
    for pth in paths:
        d.line([(P(a), P(b)) for a, b in pth], fill=vc, width=I(7 * s), joint="curve")
        # pulso que viaja
        q = (t * 0.9) % 1; n = len(pth) - 1; seg = min(n - 1, int(q * n)); f = q * n - seg
        px = pth[seg][0] + (pth[seg + 1][0] - pth[seg][0]) * f; py = pth[seg][1] + (pth[seg + 1][1] - pth[seg][1]) * f
        glow(d, px, py, 14 * s, CORAL2, 200)
    hs = s * (1.0 + 0.18 * pr)
    glow(d, hx, hy, 60 * s, CORAL, 120)
    heart(d, hx, hy - 10 * s, 0.75 * hs, CORAL)
    img.alpha_composite(lay)

def ecg(d, t, y=1180, x0=60, x1=1020, col=LIME, speed=420):
    pts = []
    for x in range(x0, x1, 6):
        ph = ((x + t * speed) % 300) / 300
        v = 0
        if 0.40 < ph < 0.45: v = -30 * math.sin((ph - 0.40) / 0.05 * math.pi)
        elif 0.47 < ph < 0.50: v = 160 * math.sin((ph - 0.47) / 0.03 * math.pi)
        elif 0.50 < ph < 0.53: v = -60 * math.sin((ph - 0.50) / 0.03 * math.pi)
        elif 0.62 < ph < 0.72: v = 26 * math.sin((ph - 0.62) / 0.10 * math.pi)
        pts.append((P(x), P(y - v)))
    d.line(pts, fill=col + (255,), width=I(6), joint="curve")
    glow(d, pts[-1][0] / K, pts[-1][1] / K, 18, col, 200)

def cell(d, x, y, r, col=CORAL, nuc=(255, 220, 120), a=255):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=col + (a,), outline=CREAM + (a,), width=I(max(2, r * 0.08)))
    d.ellipse([P(x - r * 0.38), P(y - r * 0.38), P(x + r * 0.38), P(y + r * 0.38)], fill=nuc + (a,))
    d.ellipse([P(x - r * 0.6), P(y - r * 0.7), P(x - r * 0.25), P(y - r * 0.4)], fill=(255, 255, 255, int(a * 0.5)))

def bacterium(d, x, y, s, rot, col=LIME):
    a = math.radians(rot); c, si = math.cos(a), math.sin(a)
    L_ = 34 * s
    p0 = (P(x - c * L_), P(y - si * L_)); p1 = (P(x + c * L_), P(y + si * L_))
    d.line([p0, p1], fill=(40, 90, 20, 255), width=I(30 * s))
    d.line([p0, p1], fill=col + (255,), width=I(22 * s))
    for e in (p0, p1):
        r = P(11 * s); d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=col + (255,))
    d.line([p1, (p1[0] + P(c * 26 * s + 8 * s * math.sin(rot)), p1[1] + P(si * 26 * s))], fill=col + (200,), width=I(3))

def skin_tile(d, x, y, R, t, shed):
    """mosaico de células de piel ampliadas; las de arriba se desprenden"""
    hexr = 46
    out = []
    for row in range(-5, 6):
        for col in range(-6, 7):
            cx = x + col * hexr * 1.73 + (hexr * 0.86 if row % 2 else 0); cy = y + row * hexr * 1.5
            if (cx - x) ** 2 + (cy - y) ** 2 > R * R: continue
            out.append((cx, cy, row, col))
    for cx, cy, row, col in out:
        k = (row * 7 + col * 13) % 11
        rise = 0
        if row <= -2 and shed > k / 11:
            ff = clamp((shed - k / 11) * 2.2)
            rise = ff
        dx = 40 * math.sin(k + t * 2) * rise; dy = -260 * rise * rise
        a = int(255 * (1 - rise * 0.85))
        pts = [(P(cx + dx + math.cos(math.radians(30 + 60 * j)) * hexr * 0.92), P(cy + dy + math.sin(math.radians(30 + 60 * j)) * hexr * 0.92)) for j in range(6)]
        shade = (255, 200 - k * 4, 170 - k * 5)
        d.polygon(pts, fill=shade + (a,), outline=(170, 90, 80, a))
        d.ellipse([P(cx + dx - 7), P(cy + dy - 7), P(cx + dx + 7), P(cy + dy + 7)], fill=(180, 90, 90, a))

def lens_ring(d, x, y, R, t):
    d.ellipse([P(x - R - 26), P(y - R - 26), P(x + R + 26), P(y + R + 26)], outline=(30, 40, 70, 255), width=I(30))
    d.ellipse([P(x - R - 26), P(y - R - 26), P(x + R + 26), P(y + R + 26)], outline=SKY + (255,), width=I(6))
    for k in range(24):
        a = k / 24 * 6.283 + t * 0.3
        d.line([P(x + math.cos(a) * (R + 14)), P(y + math.sin(a) * (R + 14)), P(x + math.cos(a) * (R + 36)), P(y + math.sin(a) * (R + 36))], fill=SKY + (160,), width=I(3))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        blueprint(img, t, 0.0, seed=1)
        body(img, 540, 930, 0.95, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "5 DATOS DE TU CUERPO", 76, CREAM, stroke=8)
        pill(img, 540, 420, "QUE PARECEN MENTIRA", 58, t, 0.1, face=CORAL, fg=WHITE)
        # marcadores de escáner
        for k, (mx, my, lab) in enumerate(((850, 640, "PIEL"), (240, 770, "CORAZÓN"), (860, 1010, "SANGRE"))):
            if u > 0.4 + k * 0.4:
                d.line([P(mx), P(my), P(540 + (mx - 540) * 0.35), P(my + 30)], fill=LIME + (220,), width=I(4))
                glow(d, mx, my, 12, LIME, 220)
                text(d, (mx, my - 40), lab, 38, LIME, stroke=5)
        if t > en(0) - 0.8: stamp(img, "¡Y SON REALES!", 540, 1250, t, en(0) - 0.8, size=78, rot=-5, face=CORAL)
    elif i == 1:
        blueprint(img, t, 0.15, seed=2)
        d = ImageDraw.Draw(img, "RGBA")
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
        skin_tile(dl, 540, 860, 300, t, clamp(u / 3.0))
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse([P(240), P(560), P(840), P(1160)], fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel("A")), np.array(m))))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        lens_ring(d, 540, 860, 300, t)
        # escamas que vuelan fuera
        r = np.random.RandomState(4)
        for k in range(16):
            ph = (u * 0.6 + r.rand()) % 1
            fx = 300 + r.rand() * 480 + 60 * math.sin(t * 2 + k); fy = 600 - ph * 380
            if fy < 250: continue
            s = 10 + 8 * r.rand()
            d.polygon([(P(fx - s), P(fy)), (P(fx), P(fy - s * 0.7)), (P(fx + s), P(fy)), (P(fx), P(fy + s * 0.7))], fill=(255, 210, 180, int(220 * (1 - ph))))
        counter(d, lambda v: f"{int(v):,}", 540, 1250, t, st(1) + 0.6, 1.8, 120, CREAM, 30000)
        if u > 0.3: pill(img, 540, 540, "CADA MINUTO", 48, t, st(1) + 0.3, face=LIME, fg=INK)
        if u > en(1) - st(1) - 0.9: stamp(img, "¡SIN NOTARLO!", 790, 1110, t, en(1) - 0.9, size=56, rot=6, face=CORAL)
        num_badge(img, 1, t, st(1) - 0.1)
    elif i == 2:
        blueprint(img, t, 0.35, seed=3)
        d = ImageDraw.Draw(img, "RGBA")
        bt = (t * 1.25) % 1; pr = math.exp(-bt * 9) + 0.5 * math.exp(-max(0, bt - 0.18) * 12) * (bt > 0.18)
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
        glow(dl, 540, 800, 260 + 60 * pr, CORAL, 90 + int(80 * pr))
        heart(dl, 540, 790, 3.4 * (1 + 0.12 * pr), CORAL)
        dl.ellipse([P(430), P(690), P(500), P(740)], fill=(255, 190, 190, 150))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(3):
            rr = 260 + ((bt + k / 3) % 1) * 260
            d.ellipse([P(540 - rr), P(800 - rr), P(540 + rr), P(800 + rr)], outline=CORAL2 + (int(120 * (1 - (bt + k / 3) % 1)),), width=I(5))
        ecg(d, t, 1110)
        counter(d, lambda v: f"{int(v):,}", 540, 1255, t, st(2) + 0.5, 2.2, 116, CREAM, 100000)
        if u > 0.3: pill(img, 540, 540, "LATIDOS AL DÍA", 48, t, st(2) + 0.3, face=CORAL, fg=WHITE)
        if u > 2.6: stamp(img, "¡NUNCA DESCANSA!", 540, 800, t, st(2) + 2.6, size=60, rot=-5, face=(30, 60, 160))
        num_badge(img, 2, t, st(2) - 0.1)
    elif i == 3:
        blueprint(img, t, 0.0, seed=4)
        d = ImageDraw.Draw(img, "RGBA")
        # división celular en cadena
        gen = clamp(u / 2.6) * 5
        # dibujo: interpolación entre generaciones
        gi = int(gen); f = eo(gen - gi)
        r = np.random.RandomState(7); pos = [(540.0, 830.0, 0.0)]; hist = [pos]
        for g in range(5):
            nxt = []
            for (cx, cy, a0) in pos:
                a = a0 + 1.1 + r.rand() * 0.8; dist = 175 / (1.32 ** g)
                nxt += [(cx + math.cos(a) * dist, cy + math.sin(a) * dist * 1.1, a), (cx - math.cos(a) * dist, cy - math.sin(a) * dist * 1.1, a + 1.57)]
            pos = nxt; hist.append(pos)
        gi = min(gi, 4)
        par = hist[gi]; ch = hist[gi + 1]
        rad = 125 / (1.25 ** (gi + f))
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
        for j, (px, py, _) in enumerate(par):
            for c_ in (ch[2 * j], ch[2 * j + 1]):
                x = px + (c_[0] - px) * f; y = py + (c_[1] - py) * f
                if 600 < y < 1170 and 60 < x < 1020:
                    cell(dl, x, y, rad, col=(CORAL if (j % 3) else (255, 120, 160)))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{v:.1f} MILLONES", 540, 1260, t, st(3) + 0.6, 2.4, 92, CREAM, 3.8)
        if u > 0.3: pill(img, 540, 540, "CADA SEGUNDO", 48, t, st(3) + 0.3, face=SKY, fg=INK)
        num_badge(img, 3, t, st(3) - 0.1)
        if u > en(3) - st(3) - 0.9: stamp(img, "¡CASI 4 MILLONES!", 540, 1120, t, en(3) - 0.9, size=58, rot=5, face=CORAL)
    elif i == 4:
        blueprint(img, t, 0.2, seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        # balanza
        tilt = 4 * math.sin(t * 1.6) * (1 - clamp((u - 2.5) / 1.0))
        cx, cy = 540, 700
        d.polygon([(P(cx - 70), P(1180)), (P(cx + 70), P(1180)), (P(cx), P(cy))], fill=(40, 70, 150, 255), outline=CREAM + (255,))
        a = math.radians(tilt); ax, ay = math.cos(a) * 360, math.sin(a) * 360
        d.line([P(cx - ax), P(cy - ay), P(cx + ax), P(cy + ay)], fill=CREAM + (255,), width=I(14))
        glow(d, cx, cy, 16, LIME, 200)
        for sgn in (-1, 1):
            px, py = cx + sgn * ax, cy + sgn * ay
            d.line([P(px), P(py), P(px - 150), P(py + 260)], fill=CREAM + (200,), width=I(4))
            d.line([P(px), P(py), P(px + 150), P(py + 260)], fill=CREAM + (200,), width=I(4))
            d.chord([P(px - 180), P(py + 200), P(px + 180), P(py + 320)], 0, 180, fill=(30, 50, 110, 255), outline=CREAM + (255,), width=I(5))
        lx, ly = cx - ax, cy - ay + 230; rx, ry = cx + ax, cy + ay + 230
        n = int(clamp((u - 0.2) / 1.6) * 18)
        r = np.random.RandomState(3)
        for k in range(18):
            bx = lx + (r.rand() - 0.5) * 260; by = ly - (k // 6) * 46 - r.rand() * 20; rot = r.rand() * 180 + 30 * math.sin(t * 3 + k)
            if k < n: bacterium(d, bx, by, 0.9, rot)
        r = np.random.RandomState(8)
        for k in range(10):
            bx = rx + (r.rand() - 0.5) * 240; by = ry - (k // 4) * 60 - r.rand() * 10
            if k < n: cell(d, bx, by, 34)
        if u > 0.4: text(d, (lx, ly + 130), "BACTERIAS", 40, LIME, stroke=5)
        if u > 0.9: text(d, (rx, ry + 130), "TUS CÉLULAS", 40, CORAL2, stroke=5)
        counter(d, lambda v: f"{int(v)} BILLONES", 540, 545, t, st(4) + 0.5, 2.2, 84, LIME, 38)
        if u > 3.0: stamp(img, "¡CASI 1 A 1!", 540, 1270, t, st(4) + 3.0, size=66, rot=-4, face=CORAL)
        num_badge(img, 4, t, st(4) - 0.1)
    elif i == 5:
        blueprint(img, t, 0.0, seed=6)
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
        prog = clamp((u - 0.3) / 3.6) * 2.5
        N = int(prog * 120)
        back_pts, front_pts = [], []
        for k in range(N + 1):
            ang = k / 120 * 6.283; loop = k / 120
            Rx = 330 + 18 * loop; Ry = 120 + 26 * loop
            tilt = -0.35 + 0.22 * loop
            ex, ey = math.cos(ang) * Rx, math.sin(ang) * Ry
            x = 540 + ex * math.cos(tilt) - ey * math.sin(tilt); y = 830 + ex * math.sin(tilt) + ey * math.cos(tilt)
            (front_pts if math.sin(ang) > 0 else back_pts).append((k, x, y))
        def segs(pts):
            out, cur, last = [], [], None
            for k, x, y in pts:
                if last is not None and k != last + 1: out.append(cur); cur = []
                cur.append((P(x), P(y))); last = k
            if cur: out.append(cur)
            return out
        for sgm in segs(back_pts):
            if len(sgm) > 1: dl.line(sgm, fill=CORAL + (110,), width=I(10), joint="curve")
        img_back = lay
        img.alpha_composite(img_back)
        put_sphere(img, 540, 830, 230, 1.4 - t * 0.3, "earth")
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
        for sgm in segs(front_pts):
            if len(sgm) > 1:
                dl.line(sgm, fill=(120, 10, 30, 255), width=I(18), joint="curve")
                dl.line(sgm, fill=CORAL + (255,), width=I(11), joint="curve")
        if N > 0:
            k, x, y = max(back_pts + front_pts)
            glow(dl, x, y, 24, CORAL2, 230)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} KM", 540, 1250, t, st(5) + 0.4, 3.0, 104, CREAM, 100000)
        if u > 0.2: pill(img, 540, 540, "TUS VASOS SANGUÍNEOS", 46, t, st(5) + 0.2, face=CORAL, fg=WHITE)
        if u > 3.3: pill(img, 540, 1110, f"VUELTA {min(2.5, prog):.1f}", 44, t, st(5) + 3.3, face=LIME, fg=INK)
        num_badge(img, 5, t, st(5) - 0.1)
        if u > en(5) - st(5) - 1.0: stamp(img, "¡2.5 VUELTAS!", 540, 830, t, en(5) - 1.0, size=72, rot=-5, face=CORAL)
    elif i == 6:
        blueprint(img, t, 0.3, seed=7)
        body(img, 540, 1010, 0.55, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿CUÁL TE COSTÓ", 88, CREAM, stroke=9)
        text(d, (540, 425), "MÁS CREER?", 100, LIME, stroke=9)
        labs = ("PIEL", "CORAZÓN", "CÉLULAS", "BACTERIAS", "VASOS")
        for k in range(5):
            x = 150 + k * 195; y = 620 + 14 * math.sin(t * 5 + k)
            a = back((u - 0.2 - k * 0.12) / 0.35)
            if a <= 0.01: continue
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); dl._tmp = True
            col = (CORAL, (255, 120, 160), SKY, LIME, CORAL2)[k]
            glow(dl, x, y, 70, col, 90)
            dl.ellipse([P(x - 72), P(y - 72), P(x + 72), P(y + 72)], fill=col + (255,), outline=WHITE + (255,), width=I(6))
            dl.text((P(x), P(y + 4)), str(k + 1), font=F(BLACK, 96), fill=INK + (255,), anchor="mm")
            dl.text((P(x), P(y + 110)), labs[k], font=F(BLACK, 30), fill=CREAM + (255,), anchor="mm", stroke_width=I(4), stroke_fill=(0, 0, 0, 220))
            place(img, lay, x, y, a)
        if t < en(6) - 1.5: pill(img, 540, 1290, "DIME EL NÚMERO", 60, t, st(6) + 0.8, face=LIME, fg=INK)
        else: pill(img, 540, 1290, "SÍGUEME PARA MÁS", 62, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, en(1) - 0.9, st(2) + 2.6, en(3) - 0.9, st(4) + 3.0, en(5) - 1.0]
