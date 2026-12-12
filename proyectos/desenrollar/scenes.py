# DESENROLLAR — "¿Qué pasaría si…?" cuerpo humano (se ejecuta dentro de engine/viral.py)
# Paleta: interior "bio" ciruela/vino oscuro, vasos rojo neón, ADN cian eléctrico, acentos lima
# (distinta del desierto crema/ámbar de Valle y del turquesa del Pulpo)
CRIM = (255, 60, 90); CRIM2 = (170, 20, 60); DNAC = (70, 235, 255); DNA2 = (255, 90, 200)
LIME = (190, 255, 90); PLUM = (60, 14, 50); ROSE = (255, 150, 170); COURT = (40, 150, 110)

_BB = {}
def bio_bg(img, t, dim=0.0):
    key = round(dim, 2)
    if key not in _BB:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([18, 4, 22.0]); mid = np.array([90, 16, 62.0]); bot = np.array([30, 6, 30.0])
        g = np.exp(-((x * 0.9) ** 2 + ((y - 0.45) * 1.8) ** 2))[..., None]
        arr = top * (1 - g) + mid * g
        arr = arr * (1 - 0.4 * np.clip((y - 0.7) / 0.3, 0, 1))[..., None] + bot * 0.4 * np.clip((y - 0.7) / 0.3, 0, 1)[..., None]
        # capilares de fondo
        r = np.random.RandomState(7); cap = np.zeros((h, w))
        for k in range(26):
            px, py = r.rand() * w, r.rand() * h; ang = r.rand() * 6.28
            for s in range(120):
                ang += (r.rand() - 0.5) * 0.5; px += math.cos(ang); py += math.sin(ang)
                if 0 <= px < w and 0 <= py < h: cap[int(py), int(px)] = 1
        arr = arr + cap[..., None] * np.array([120, 20, 50.0]) * 0.55
        arr = arr * (1 - dim)
        _BB[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BB[key], (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # glóbulos flotando
    for k in range(9):
        x = (130 + k * 117 + 40 * math.sin(t * 0.7 + k)) % W
        y = (300 + k * 137 - t * (20 + k * 4)) % 1100 + 260
        rr = 16 + (k % 3) * 6
        d.ellipse([P(x - rr), P(y - rr * 0.7), P(x + rr), P(y + rr * 0.7)], fill=(200, 40, 70, 150))
        d.ellipse([P(x - rr * 0.45), P(y - rr * 0.3), P(x + rr * 0.45), P(y + rr * 0.3)], fill=(140, 20, 50, 150))

def helix(d, x0, y0, x1, y1, t, prog=1.0, amp=34, turns=None, w=7):
    """doble hélice de (x0,y0) a (x1,y1), dibujada hasta 'prog'"""
    L_ = math.hypot(x1 - x0, y1 - y0)
    if L_ < 1 or prog <= 0: return
    ux, uy = (x1 - x0) / L_, (y1 - y0) / L_; nx, ny = -uy, ux
    n = max(8, int(L_ * prog / 6)); turns = turns or L_ / 110
    pa, pb = [], []
    for k in range(n + 1):
        s = k / n * prog
        ph = s * turns * 6.283 + t * 3
        cx, cy = x0 + ux * L_ * s, y0 + uy * L_ * s
        pa.append((cx + nx * amp * math.sin(ph), cy + ny * amp * math.sin(ph)))
        pb.append((cx - nx * amp * math.sin(ph), cy - ny * amp * math.sin(ph)))
        if k % 3 == 0:
            d.line([P(pa[-1][0]), P(pa[-1][1]), P(pb[-1][0]), P(pb[-1][1])], fill=(255, 255, 255, 150), width=I(3))
    d.line([c for p in pa for c in (P(p[0]), P(p[1]))], fill=DNAC + (255,), width=I(w))
    d.line([c for p in pb for c in (P(p[0]), P(p[1]))], fill=DNA2 + (255,), width=I(w))

def cell(d, x, y, r, t):
    glow(d, x, y, r * 1.1, (255, 120, 170), 90)
    pts = [(P(x + (r + 6 * math.sin(a * 5 + t * 2)) * math.cos(a)), P(y + (r + 6 * math.sin(a * 5 + t * 2)) * math.sin(a))) for a in np.linspace(0, 6.283, 60)]
    d.polygon(pts, fill=(255, 140, 180, 255), outline=WHITE + (255,))
    d.ellipse([P(x - r * 0.42), P(y - r * 0.42), P(x + r * 0.42), P(y + r * 0.42)], fill=(120, 30, 110, 255), outline=(255, 220, 240, 255), width=I(4))
    for k in range(4):
        a = k * 1.6 + t * 0.5
        d.ellipse([P(x + math.cos(a) * r * 0.68 - 10), P(y + math.sin(a) * r * 0.68 - 6), P(x + math.cos(a) * r * 0.68 + 10), P(y + math.sin(a) * r * 0.68 + 6)], fill=(255, 200, 120, 255))

def vessel_path(n=900, seed=3):
    r = np.random.RandomState(seed); pts = []; x, y, a = 120.0, 330.0, 0.0
    for k in range(n):
        a += (r.rand() - 0.5) * 0.35
        x += math.cos(a) * 9; y += math.sin(a) * 9 + 0.0
        if x > 980: a = math.pi - a; x = 980
        if x < 100: a = math.pi - a; x = 100
        if y < 330: a = -a; y = 330
        if y > 1210: a = -a; y = 1210
        pts.append((x, y))
    return pts
VP = vessel_path()

def body_glow(img, x, y, s, t, k=1.0):
    """silueta humana translúcida con red de vasos"""
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    def E(a, b, c, e, col): d.ellipse([P(x + a * s), P(y + b * s), P(x + c * s), P(y + e * s)], fill=col)
    col = (255, 160, 190, 70)
    E(-70, -420, 70, -280, col)
    d.rounded_rectangle([P(x - 130 * s), P(y - 270 * s), P(x + 130 * s), P(y + 60 * s)], P(70 * s), fill=col)
    for sx in (-1, 1):
        d.line([P(x + sx * 125 * s), P(y - 230 * s), P(x + sx * 200 * s), P(y + 40 * s)], fill=col, width=I(56 * s))
        d.line([P(x + sx * 60 * s), P(y + 40 * s), P(x + sx * 80 * s), P(y + 400 * s)], fill=col, width=I(70 * s))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    # aorta + ramas
    pul = 0.5 + 0.5 * math.sin(t * 7)
    br = [((0, -300), (0, 20)), ((0, -200), (-190, 30)), ((0, -200), (190, 30)), ((0, 20), (-75, 390)), ((0, 20), (75, 390)),
          ((0, -300), (-30, -380)), ((0, -300), (30, -380)), ((0, -120), (-100, -40)), ((0, -120), (100, -40)), ((-40, 150), (-110, 230)), ((40, 150), (110, 230))]
    for (a, b), (c, e) in br:
        d.line([P(x + a * s), P(y + b * s), P(x + (a + c) / 2 * s + 10 * s), P(y + (b + e) / 2 * s), P(x + c * s), P(y + e * s)], fill=CRIM + (int(220 * k),), width=I(7 * s))
    for (a, b), (c, e) in br:
        d.line([P(x + a * s + 8 * s), P(y + b * s), P(x + c * s + 8 * s), P(y + e * s)], fill=(90, 140, 255, int(170 * k)), width=I(4 * s))
    heart(d, x + 20 * s, y - 190 * s, 0.7 * s * (1 + 0.08 * pul), CRIM)
    glow(d, x + 20 * s, y - 190 * s, 50 * s, CRIM, int(90 + 60 * pul))

def spool(d, x, y, r, t):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(120, 60, 40, 255), outline=(60, 30, 20, 255), width=I(6))
    for k in range(7):
        rr = r * (0.9 - k * 0.09)
        d.arc([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], t * 200 + k * 40, t * 200 + k * 40 + 260, fill=CRIM + (255,), width=I(10))
    d.ellipse([P(x - r * 0.2), P(y - r * 0.2), P(x + r * 0.2), P(y + r * 0.2)], fill=(60, 30, 20, 255))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        bio_bg(img, t, 0.0)
        body_glow(img, 400, 860, 1.05, t)
        d = ImageDraw.Draw(img, "RGBA")
        # hilo rojo saliendo de la mano hacia un carrete que gira
        hx, hy = 400 + 200 * 1.05, 860 + 40 * 1.05
        pts = [(hx + k * 6, hy + 40 * math.sin(k / 9 - t * 6) * (k / 60) + k * 3.2) for k in range(61)]
        d.line([c for p in pts for c in (P(p[0]), P(p[1]))], fill=CRIM + (255,), width=I(9))
        spool(d, pts[-1][0] + 40, pts[-1][1] + 30, 110, t)
        glow(d, hx, hy, 26, CRIM, 160)
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, YEL, stroke=8)
        pill(img, 540, 420, "DESENROLLARAS TU CUERPO", 54, t, 0.15, face=DNAC, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡COMO UN HILO!", 540, 1280, t, en(0) - 0.8, size=78, rot=-5, face=CRIM)
    elif i == 1:
        bio_bg(img, t, 0.25)
        d = ImageDraw.Draw(img, "RGBA")
        cell(d, 250, 620, 150, t)
        k = eo(clamp((u - 0.6) / 2.6))
        # ADN que sale del núcleo y se estira hacia abajo junto a una persona
        top, base = 560, 1320
        d.line([P(250), P(620), P(540), P(top)], fill=DNAC + (int(200 * k),), width=I(5))
        helix(d, 540, base - (base - top) * k, 540, base, t, 1.0, amp=30) if k > 0.02 else None
        # regla de 2 m
        d.line([P(640), P(top), P(640), P(base)], fill=WHITE + (200,), width=I(4))
        for m in range(5):
            yy = base - (base - top) * m / 4
            d.line([P(630), P(yy), P(670), P(yy)], fill=WHITE + (220,), width=I(4))
            text(d, (725, yy), f"{m * 0.5:g} m", 34, WHITE, stroke=4)
        figure(img, 960, base - 0.85 * (base - top) / 2 - 10, 1.0 * (0.85 * (base - top)) / 300 * 0.95, col=LIME)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{v:.1f} M", 540, 340, t, st(1) + 0.6, 2.6, 110, DNAC, 2.0)
        if u > 3.0: pill(img, 260, 860, "1 SOLA CÉLULA", 44, t, st(1) + 3.0, face=ROSE, fg=INK)
        if u > 3.8: stamp(img, "¡MÁS ALTO QUE TÚ!", 540, 470, t, st(1) + 3.8, size=58, rot=-4, face=CRIM)
    elif i == 2:
        bio_bg(img, t, 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.4) / 1.8))
        # cancha (media) que se despliega
        cx, cy = 540, 960
        cw, chh = 380 + 0 * k, 560
        sc = k
        if sc > 0.02:
            x0, x1 = cx - cw * sc, cx + cw * sc; y0, y1 = cy - chh / 2 * sc, cy + chh / 2 * sc
            d.rectangle([P(x0 - 20), P(y0 - 20), P(x1 + 20), P(y1 + 20)], fill=(30, 110, 80, 255))
            d.rectangle([P(x0), P(y0), P(x1), P(y1)], fill=COURT + (255,), outline=WHITE + (255,), width=I(6))
            d.line([P(x0 + (x1 - x0) * 0.12), P(y0), P(x0 + (x1 - x0) * 0.12), P(y1)], fill=WHITE + (255,), width=I(5))
            d.line([P(x1 - (x1 - x0) * 0.12), P(y0), P(x1 - (x1 - x0) * 0.12), P(y1)], fill=WHITE + (255,), width=I(5))
            d.line([P(x0 + (x1 - x0) * 0.12), P(cy), P(x1 - (x1 - x0) * 0.12), P(cy)], fill=WHITE + (255,), width=I(5))
            d.line([P(cx), P(y0), P(cx), P(cy)], fill=WHITE + (255,), width=I(5))
            # red
            d.rectangle([P(x0 - 30), P(y1 - 8), P(x1 + 30), P(y1 + 8)], fill=(240, 240, 240, 255))
        # pulmones que se encogen y "vuelan" a la cancha
        a = 1 - k
        if a > 0.02:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            lungs(dl, 540, 900, 1.1, 0.5 + 0.5 * math.sin(t * 4))
            place(img, lay, 540, 900, 0.4 + 0.6 * a, 0, a)
        else:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            lungs(dl, 540, 900, 1.1, 0.5 + 0.5 * math.sin(t * 4))
            place(img, lay, 540, 1100, 0.32, 0, 1)
        d = ImageDraw.Draw(img, "RGBA")
        figure(img, 830, 1130, 0.32, col=LIME, arms=0.8)
        counter(d, lambda v: f"~{int(v)} M²", 540, 340, t, st(2) + 0.4, 2.0, 110, LIME, 80)
        if u > 2.3: pill(img, 540, 470, "MEDIA CANCHA DE TENIS", 48, t, st(2) + 2.3, face=LIME, fg=INK)
    elif i == 3:
        bio_bg(img, t, 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.1) / 3.4))
        n = max(2, int(len(VP) * k))
        seg = VP[:n]
        d.line([c for p in seg for c in (P(p[0]), P(p[1] + 120))][: 2 * n], fill=CRIM2 + (255,), width=I(18))
        d.line([c for p in seg for c in (P(p[0]), P(p[1] + 120))][: 2 * n], fill=CRIM + (255,), width=I(10))
        hx, hy = seg[-1][0], seg[-1][1] + 120
        glow(d, hx, hy, 30, (255, 200, 210), 200)
        # tapa oscura arriba para el contador
        d.rounded_rectangle([P(140), P(270), P(940), P(410)], P(40), fill=(20, 4, 20, 200))
        counter(d, lambda v: f"{int(v):,} KM", 540, 340, t, st(3) + 0.1, 3.4, 108, YEL, 100000)
        if u > 3.2: stamp(img, "¡CIEN MIL!", 540, 1290, t, st(3) + 3.2, size=70, rot=4, face=CRIM)
    elif i == 4:
        bio_bg(img, t, 0.55)
        cx, cy, R = 540, 840, 260
        put_sphere(img, cx, cy, R, t * 0.4, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        k = clamp((u - 0.2) / 2.6) * 2.5
        # vueltas alrededor (elipses inclinadas, se dibujan progresivamente)
        for v in range(3):
            frac = clamp(k - v)
            if frac <= 0: continue
            rx, ry = R + 40 + v * 34, 90 + v * 30
            tilt = -18 + v * 14
            pts = []
            for j in range(int(120 * frac) + 1):
                a = j / 120 * 6.283
                px, py = rx * math.cos(a), ry * math.sin(a)
                ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
                pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
            if len(pts) > 1:
                d.line([c for p in pts for c in (P(p[0]), P(p[1]))], fill=CRIM + (255,), width=I(10))
                glow(d, pts[-1][0], pts[-1][1], 18, (255, 220, 230), 200)
        counter(d, lambda v: f"{v:.1f} VUELTAS", 540, 340, t, st(4) + 0.2, 2.6, 100, YEL, 2.5)
        if u > 2.7: stamp(img, "¡A LA TIERRA!", 540, 1250, t, st(4) + 2.7, size=72, rot=-4, face=CRIM)
    elif i == 5:
        bio_bg(img, t, 0.7)
        d = ImageDraw.Draw(img, "RGBA")
        stars(d, t, n=90, seed=5, y0=260, y1=1340)
        # sistema solar en vertical: Sol arriba, Plutón abajo
        sun(d, 200, 360, 70, t)
        pl = [(260, 460, 8, (180, 180, 180)), (300, 540, 12, (240, 200, 120)), (340, 620, 13, (80, 160, 255)), (380, 700, 10, (230, 100, 60)),
              (450, 820, 30, (220, 170, 120)), (530, 950, 26, (230, 210, 150)), (610, 1080, 18, (150, 220, 240)), (690, 1190, 17, (70, 110, 240)), (780, 1290, 9, (220, 190, 170))]
        for x, y, r, c in pl: d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=c + (255,))
        text(d, (870, 1290), "PLUTÓN", 34, WHITE, stroke=5)
        k1 = eo(clamp((u - 0.3) / 2.2)); k2 = eo(clamp((u - 2.6) / 1.6))
        ex, ey = 340, 620
        if k1 > 0: helix(d, ex, ey, ex + (780 - ex) * k1, ey + (1290 - ey) * k1, t, 1.0, amp=16, w=5)
        if k2 > 0: helix(d, 800, 1270, 800 + (380 - 800) * k2, 1270 + (600 - 1270) * k2, t, 1.0, amp=12, w=4)
        pill(img, 760, 520, "TODO TU ADN", 48, t, st(5) + 0.3, face=DNAC, fg=INK)
        if u > 3.4: stamp(img, "¡Y VUELVE!", 620, 1180, t, st(5) + 3.4, size=72, rot=-5, face=DNA2)
    elif i == 6:
        bio_bg(img, t, 0.2)
        put_sphere(img, 540, 1000, 190, t * 0.4, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        for v in range(3):
            a0 = t * 120 + v * 120
            d.arc([P(540 - 240 - v * 26), P(1000 - 80 - v * 22), P(540 + 240 + v * 26), P(1000 + 80 + v * 22)], a0, a0 + 230, fill=CRIM + (255,), width=I(9))
        text(d, (1000 - 70, 860 - 10 * math.sin(t * 3)), "?", 120, YEL, stroke=8)
        text(d, (540, 330), "¿CUÁNTAS VUELTAS", 80, WHITE, stroke=9)
        text(d, (540, 440), "CREÍAS QUE DABAN?", 76, YEL, stroke=9)
        if t < en(6) - 1.5: pill(img, 540, 600, "DIME EL NÚMERO", 64, t, st(6) + 0.6, face=DNAC, fg=INK)
        else: pill(img, 540, 600, "SÍGUEME PARA MÁS", 64, t, en(6) - 1.5, face=CRIM, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.8, st(3) + 3.2, st(4) + 2.7, st(5) + 3.4]
