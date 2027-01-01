# SALTOTODOS — "¿Qué pasaría si…?" todos los humanos saltan a la vez (se ejecuta dentro de engine/viral.py)
# Paleta: cielo diurno — azul celeste a turquesa claro, césped verde lima, acentos amarillo sol y coral
# (distinta de la nebulosa vino/coral de agujeronegro)
SKYT = (28, 96, 190); SKYB = (140, 214, 240); GRASS = (88, 180, 70); GRASSD = (50, 128, 52)
SUNY = (255, 214, 60); CORAL = (255, 96, 86); NAVY = (14, 30, 70); CREAM = (255, 248, 230); LIME = (190, 240, 90)
SHIRTS = [(255, 96, 86), (255, 214, 60), (70, 150, 255), (255, 150, 200), (120, 220, 140), (255, 160, 60), (180, 120, 255), (250, 250, 250)]

_BG = {}
def day_bg(img, ground=True, gy=1080, tone=0.0):
    key = (ground, gy, round(tone, 2))
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array(SKYT, float) * (1 - tone) + np.array([10, 20, 50.0]) * tone
        bot = np.array(SKYB, float) * (1 - tone) + np.array([60, 80, 120.0]) * tone
        f = np.clip(y / 0.75, 0, 1)[..., None]
        arr = top * (1 - f) + bot * f + 0 * x[..., None]
        sunr = np.exp(-(((x - 0.55) * 1.6) ** 2 + ((y - 0.2) * 3.0) ** 2))[..., None]
        arr = arr + sunr * np.array([120, 90, 20.0]) * (1 - tone)
        if ground:
            g0 = gy / H
            m = (y >= g0)[..., 0]
            fg = np.clip((y - g0) / (1 - g0 + 1e-6), 0, 1)
            gcol = np.array(GRASS, float) * (1 - fg)[..., None] + np.array(GRASSD, float) * fg[..., None]
            arr[m] = gcol[m]
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

def fluffy(d, x, y, s, a=230):
    for dx, dy, r in ((-60, 10, 50), (0, -10, 70), (60, 10, 52), (110, 20, 38), (-105, 22, 36)):
        d.ellipse([P(x + (dx - r) * s), P(y + (dy - r) * s), P(x + (dx + r) * s), P(y + (dy + r) * s)], fill=(255, 255, 255, a))

def sky_clouds(d, t, a=230):
    for k, (x, y, s, sp) in enumerate(((160, 300, 0.8, 14), (760, 360, 1.0, 9), (430, 520, 0.6, 18), (980, 560, 0.7, 12))):
        xx = (x + sp * t) % 1400 - 160
        fluffy(d, xx, y, s, a)

def person(d, x, y, s, col, arms=1.0):
    """persona simple: pies en (x, y)"""
    lw = I(9 * s)
    d.line([P(x - 8 * s), P(y - 40 * s), P(x - 12 * s), P(y)], fill=NAVY + (255,), width=lw)
    d.line([P(x + 8 * s), P(y - 40 * s), P(x + 12 * s), P(y)], fill=NAVY + (255,), width=lw)
    d.rounded_rectangle([P(x - 18 * s), P(y - 92 * s), P(x + 18 * s), P(y - 36 * s)], P(12 * s), fill=col + (255,))
    ay = -88 - 40 * arms
    d.line([P(x - 16 * s), P(y - 84 * s), P(x - 34 * s), P(y + ay * s)], fill=col + (255,), width=lw)
    d.line([P(x + 16 * s), P(y - 84 * s), P(x + 34 * s), P(y + ay * s)], fill=col + (255,), width=lw)
    d.ellipse([P(x - 17 * s), P(y - 130 * s), P(x + 17 * s), P(y - 96 * s)], fill=SKIN + (255,))
    d.chord([P(x - 18 * s), P(y - 133 * s), P(x + 18 * s), P(y - 108 * s)], 180, 360, fill=(60, 40, 30, 255))

RC = np.random.RandomState(4)
CROWD = sorted([(RC.rand() * 1160 - 40, RC.rand(), RC.randint(len(SHIRTS)), RC.rand() * 6.28) for _ in range(150)], key=lambda c: c[1])
def crowd(img, t, y0=1000, y1=1340, jump=0.0, sync=True, rows=1.0):
    """multitud en perspectiva; jump = altura del salto (0..1)"""
    d = ImageDraw.Draw(img, "RGBA")
    for x, dep, ci, ph in CROWD:
        if dep > rows: continue
        y = y0 + (y1 - y0) * dep; s = 0.45 + 0.75 * dep
        h = jump * (70 * s)
        if not sync: h = max(0, math.sin(t * 7 + ph)) * 50 * s * jump
        if h > 2: d.ellipse([P(x - 20 * s), P(y - 6 * s), P(x + 20 * s), P(y + 6 * s)], fill=(20, 60, 20, 90))
        person(d, x, y - h, s, SHIRTS[ci], arms=0.3 + 0.7 * jump)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        day_bg(img, gy=1000)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t)
        sun(d, 860, 620, 80, t)
        jp = abs(math.sin(t * 3.2))
        crowd(img, t, 1000, 1360, jump=jp)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 82, CREAM, stroke=9)
        pill(img, 540, 415, "TODOS SALTAMOS", 60, t, 0.0, face=SUNY, fg=NAVY)
        if t > en(0) - 0.8: stamp(img, "¡A LA VEZ!", 540, 760, t, en(0) - 0.8, size=92, rot=-5, face=CORAL)
    elif i == 1:
        day_bg(img, ground=False, tone=0.15)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t, 150)
        # silueta del estado (Rhode Island estilizado) que se llena de gente
        poly = [(300, 560), (640, 540), (700, 700), (760, 820), (720, 1000), (800, 1150), (640, 1250), (470, 1210), (330, 1260), (280, 1050), (310, 800)]
        glow(d, 540, 900, 300, LIME, 60, 6)
        d.polygon([(P(a), P(b)) for a, b in poly], fill=(110, 200, 90, 255), outline=NAVY + (255,))
        d.line([(P(a), P(b)) for a, b in poly + [poly[0]]], fill=NAVY + (255,), width=I(8))
        # puntitos de gente entrando
        fill = eo(clamp((u - 0.1) / 3.6))
        RD = np.random.RandomState(8)
        from PIL import ImageDraw as _D
        mask = Image.new("L", (W, H), 0); _D.Draw(mask).polygon(poly, fill=255); mk = np.array(mask)
        n = int(900 * fill); k = 0; tries = 0
        while k < n and tries < 6000:
            tries += 1
            px, py = 280 + RD.rand() * 520, 540 + RD.rand() * 720
            ci = RD.randint(len(SHIRTS))
            if mk[int(py), int(px)] == 0: continue
            d.ellipse([P(px - 5), P(py - 5), P(px + 5), P(py + 5)], fill=SHIRTS[ci] + (255,)); k += 1
        # flechas entrando desde los bordes
        for k2 in range(6):
            an = k2 / 6 * 6.283 + t * 0.3
            r0 = 520 - (t * 160 + k2 * 80) % 200
            x0, y0 = 540 + math.cos(an) * r0, 900 + math.sin(an) * r0 * 1.1
            if 250 < y0 < 1350: person(d, x0, y0, 0.45, SHIRTS[k2], 0.2)
        counter(d, lambda v: f"{int(v):,} MILLONES", 540, 330, t, st(1) + 0.1, 2.4, 92, SUNY, 8000)
        text(d, (540, 435), "DE PERSONAS", 50, CREAM, stroke=6)
        if u > 3.7: stamp(img, "RHODE ISLAND", 540, 1290, t, st(1) + 3.7, size=70, rot=4, face=CORAL)
    elif i == 2:
        day_bg(img, ground=False, tone=0.05)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t, 140)
        # balanza: la Tierra hunde su plato, la humanidad ni se nota
        tilt = 16 * eo(clamp((u - 0.3) / 1.2))
        cx, cy = 540, 760
        a = math.radians(tilt)
        lx, ly = cx - 360 * math.cos(a), cy + 360 * math.sin(a)
        rx, ry = cx + 360 * math.cos(a), cy - 360 * math.sin(a)
        d.polygon([(P(cx), P(cy)), (P(cx - 90), P(1240)), (P(cx + 90), P(1240))], fill=NAVY + (255,))
        d.rounded_rectangle([P(cx - 200), P(1230), P(cx + 200), P(1270)], P(14), fill=NAVY + (255,))
        d.line([P(lx), P(ly), P(rx), P(ry)], fill=NAVY + (255,), width=I(18))
        d.ellipse([P(cx - 24), P(cy - 24), P(cx + 24), P(cy + 24)], fill=SUNY + (255,))
        for px, py in ((lx, ly), (rx, ry)):
            d.line([P(px), P(py), P(px - 110), P(py + 170)], fill=NAVY + (255,), width=I(6))
            d.line([P(px), P(py), P(px + 110), P(py + 170)], fill=NAVY + (255,), width=I(6))
            d.chord([P(px - 140), P(py + 130), P(px + 140), P(py + 210)], 0, 180, fill=CREAM + (255,))
        put_sphere(img, lx, ly + 20, 125, t * 0.3, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        # humanidad = un puntito en el otro plato
        glow(d, rx, ry + 150, 20, CORAL, 160, 4)
        d.ellipse([P(rx - 7), P(ry + 143), P(rx + 7), P(ry + 157)], fill=CORAL + (255,))
        if u > 1.2:
            text(d, (rx, ry + 60), "HUMANOS", 40, CREAM, stroke=6)
        counter(d, lambda v: f"× {int(v)} BILLONES", 540, 330, t, st(2) + 0.2, 2.2, 96, SUNY, 10)
        text(d, (540, 435), "PESA MÁS LA TIERRA", 50, CREAM, stroke=6)
        if u > 3.6: stamp(img, "¡NI SE COMPARA!", 540, 1320, t, st(2) + 3.6, size=72, rot=-4, face=CORAL)
    elif i == 3:
        day_bg(img, gy=1120, tone=0.0)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t, 160)
        # lupa gigante sobre el suelo: un átomo y una flecha diminuta
        cx, cy, R = 540, 800, 300
        k = eo(clamp((u - 0.1) / 0.6))
        d.line([P(cx + R * 0.72), P(cy + R * 0.72), P(cx + R * 1.15), P(cy + R * 1.15)], fill=NAVY + (255,), width=I(44))
        d.ellipse([P(cx - R - 20), P(cy - R - 20), P(cx + R + 20), P(cy + R + 20)], fill=NAVY + (255,))
        d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=(230, 246, 255, 255))
        # átomo dentro
        ar = 150 * k
        if ar > 2:
            for j in range(3):
                lay = Image.new("RGBA", (I(2 * ar + 20), I(2 * ar + 20)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.ellipse([I(10), I(10 + ar * 0.65), I(10 + 2 * ar), I(10 + ar * 1.35)], outline=(40, 110, 220, 255), width=I(7))
                lay = lay.rotate(j * 60 + t * 20, resample=Image.BICUBIC)
                img.alpha_composite(lay, (int(P(cx) - lay.width / 2), int(P(cy) - lay.height / 2)))
            d = ImageDraw.Draw(img, "RGBA")
            glow(d, cx, cy, 30, CORAL, 200, 5)
            d.ellipse([P(cx - 26), P(cy - 26), P(cx + 26), P(cy + 26)], fill=CORAL + (255,))
            for j in range(3):
                an = t * 3 + j * 2.1
                ex, ey = cx + math.cos(an) * ar, cy + math.sin(an) * ar * 0.35
                d.ellipse([P(ex - 11), P(ey - 11), P(ex + 11), P(ey + 11)], fill=SUNY + (255,))
        if u > 1.4:
            text(d, (cx, cy + R - 60), "1 ÁTOMO", 44, NAVY, stroke=0)
        text(d, (540, 300), "LA TIERRA SE HUNDE", 64, CREAM, stroke=8)
        pill(img, 540, 410, "MENOS QUE UN ÁTOMO", 56, t, st(3) + 0.3, face=SUNY, fg=NAVY)
        if u > 3.1: stamp(img, "¡LA ÓRBITA NI SE ENTERA!", 540, 1290, t, st(3) + 3.1, size=60, rot=4, face=CORAL)
    elif i == 4:
        day_bg(img, gy=1000, tone=0.1)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t, 160)
        land = clamp((u - 0.3) / 0.3)
        jp = 1 - eo(land)
        # ondas de sonido saliendo del suelo
        if land > 0:
            for k in range(6):
                rr = ((u - 0.5) * 380 + k * 140) % 840
                aa = int(200 * (1 - rr / 840))
                d.arc([P(540 - rr * 1.3), P(1000 - rr), P(540 + rr * 1.3), P(1000 + rr)], 180, 360, fill=CREAM + (aa,), width=I(10))
        crowd(img, t, 1000, 1360, jump=jp)
        d = ImageDraw.Draw(img, "RGBA")
        sh = 6 * math.sin(t * 50) if land > 0 else 0
        if land > 0: text(d, (540 + sh, 640), "BRRRRUUUM", 110, SUNY, stroke=10)
        timechip(img, "VARIOS SEGUNDOS", t, st(4) + 0.6, y=330, col=CORAL)
        if u > 3.0: stamp(img, "¡UN RUGIDO GIGANTE!", 540, 800, t, st(4) + 3.0, size=72, rot=-4, face=CORAL)
    elif i == 5:
        day_bg(img, gy=1060, tone=0.35)
        d = ImageDraw.Draw(img, "RGBA")
        # autopista con tapón infinito
        d.polygon([(P(440), P(1060)), (P(640), P(1060)), (P(1080), P(1370)), (P(0), P(1370))], fill=(70, 74, 86, 255))
        for k in range(7):
            yy = 1075 + k * 46; sc = 0.2 + k * 0.13
            for j in range(-3, 4):
                xx = 540 + j * 150 * sc * 1.8
                col = SHIRTS[(j + k) % len(SHIRTS)]
                car(d, xx, yy, sc, col)
                if int(t * 3 + j + k) % 2 == 0: d.ellipse([P(xx - 95 * sc), P(yy - 14 * sc), P(xx - 75 * sc), P(yy + 6 * sc)], fill=(255, 40, 40, 255))
        # teléfono sin señal
        px, py = 540, 720
        k = back((u - 0.1) / 0.4)
        if k > 0.01:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.rounded_rectangle([P(px - 150), P(py - 260), P(px + 150), P(py + 260)], P(40), fill=NAVY + (255,))
            dl.rounded_rectangle([P(px - 130), P(py - 230), P(px + 130), P(py + 230)], P(24), fill=(230, 240, 255, 255))
            for b in range(4):
                bx = px - 60 + b * 36; bh = 30 + b * 24
                dl.rectangle([P(bx), P(py - 40 - bh), P(bx + 24), P(py - 40)], fill=(190, 190, 200, 255))
            dl.line([P(px - 80), P(py - 160), P(px + 80), P(py - 20)], fill=CORAL + (255,), width=I(16))
            text(dl, (px, py + 60), "SIN", 56, CORAL, stroke=0)
            text(dl, (px, py + 130), "SEÑAL", 56, CORAL, stroke=0)
            place(img, lay, px, py, k, 6 * math.sin(t * 2))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} MILLONES", 540, 300, t, st(5) + 0.1, 2.2, 90, SUNY, 5000)
        text(d, (540, 400), "DE CELULARES", 50, CREAM, stroke=6)
        if u > 3.3: stamp(img, "¡EL PEOR TAPÓN!", 540, 1020, t, st(5) + 3.3, size=72, rot=4, face=CORAL)
    elif i == 6:
        day_bg(img, gy=1120, tone=0.0)
        d = ImageDraw.Draw(img, "RGBA")
        sky_clouds(d, t, 200)
        text(d, (540, 320), "¿CUÁNTOS AÑOS", 92, CREAM, stroke=9)
        text(d, (540, 430), "TARDARÍAS EN VOLVER?", 70, SUNY, stroke=8)
        # casita lejana y una persona caminando hacia ella
        house(d, 820, 1110, 1.6, CORAL)
        k = clamp(u / 4.5)
        person(d, 240 + 380 * k, 1120 + 4 * math.sin(t * 10), 1.3, SHIRTS[2], 0.15)
        # calendario con años pasando
        yrs = int(1 + 9 * eo(clamp(u / 3.0)))
        d.rounded_rectangle([P(330), P(560), P(750), P(900)], P(30), fill=CREAM + (255,), outline=NAVY + (255,), width=I(8))
        d.rounded_rectangle([P(330), P(560), P(750), P(650)], P(30), fill=CORAL + (255,))
        text(d, (540, 606), "AÑOS", 50, CREAM, stroke=0)
        text(d, (540, 780), f"{yrs}?", 150, NAVY, stroke=0)
        if t < en(6) - 1.5: pill(img, 540, 1270, "DIME EL NÚMERO", 66, t, st(6) + 0.6, face=SUNY, fg=NAVY)
        else: pill(img, 540, 1270, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.7, st(2) + 3.6, st(3) + 3.1, st(4) + 0.5, st(4) + 3.0, st(5) + 3.3]
