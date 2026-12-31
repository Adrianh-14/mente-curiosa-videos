# DESHIELO — "¿Qué pasaría si…?" se derrite todo el hielo del planeta (corre dentro de engine/viral.py)
# Paleta: luz polar de día — cielo cian pálido / blanco, hielo azul glaciar, mar azul petróleo profundo, acentos coral y amarillo sol
# (distinta de la nebulosa esmeralda/magenta de magnetar y del magma de túnel)
ICEW = (240, 250, 255); ICEB = (150, 210, 240); ICED = (70, 140, 200); SEA = (10, 70, 110); SEAD = (4, 30, 60)
CORAL = (255, 105, 80); SUNY = (255, 214, 90); NAVY = (8, 24, 44); SNOW = (255, 255, 255)

_BG = {}
def polar_bg(img, dusk=0.0):
    key = round(dusk, 2)
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([60, 140, 200.0]) * (1 - dusk) + np.array([30, 50, 110.0]) * dusk
        hor = np.array([215, 238, 250.0]) * (1 - dusk) + np.array([250, 170, 130.0]) * dusk
        f = np.clip(y / 0.7, 0, 1) ** 1.3
        arr = top * (1 - f)[..., None] + hor * f[..., None]
        g = np.exp(-(((x - 0.45) * 1.6) ** 2 + ((y - 0.22) * 3.0) ** 2))[..., None]
        arr = arr + g * np.array([60, 50, 20.0])
        arr = arr + np.zeros((h, w, 1))
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

_WAT = {}
def water(img, level, t, a=235, bottom=1380):
    """mar translúcido desde y=level hasta bottom, con olas"""
    if level >= bottom: return
    if "g" not in _WAT:
        hh = 480; y = np.linspace(0, 1, hh)[:, None]
        arr = np.array(SEA, float) * (1 - y[..., None]) + np.array(SEAD, float) * y[..., None]
        arr = np.repeat(arr, 4, axis=1)
        _WAT["g"] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC)
    lay = layer(); dl = ImageDraw.Draw(lay)
    pts = [(0, P(bottom))]
    for xx in range(0, W + 1, 20):
        pts.append((P(xx), P(level + 10 * math.sin(xx * 0.018 + t * 2.4) + 5 * math.sin(xx * 0.05 - t * 3.1))))
    pts.append((P(W), P(bottom)))
    mask = Image.new("L", (W * K, H * K), 0); ImageDraw.Draw(mask).polygon(pts, fill=a)
    lay.paste(_WAT["g"], (0, 0), mask)
    dl = ImageDraw.Draw(lay)
    dl.line(pts[1:-1], fill=(200, 240, 255, 230), width=I(5))
    for k in range(9):
        yy = level + 40 + k * 70
        if yy > bottom - 10: break
        xx = (k * 230 + t * 60 * (1 + k % 3)) % 1200 - 60
        dl.line([P(xx), P(yy), P(xx + 90), P(yy)], fill=(140, 210, 240, 70), width=I(3))
    img.alpha_composite(lay)

RS = np.random.RandomState(8)
FLAKES = [(RS.rand() * W, RS.rand() * 1100, 2 + 3 * RS.rand(), RS.rand() * 6.28) for _ in range(36)]
def drips(d, t, a=1.0):
    for x, y, r, ph in FLAKES:
        yy = 250 + (y + t * 50) % 1100; xx = x + 14 * math.sin(t + ph)
        aa = int(a * (150 + 80 * math.sin(t * 2 + ph)))
        d.ellipse([P(xx - r), P(yy - r), P(xx + r), P(yy + r)], fill=SNOW + (aa,))

def glacier(d, x0, x1, top, base, t, melt=0.0, seed=1):
    """bloque de hielo con grietas y gotas"""
    rs = np.random.RandomState(seed)
    n = 9; pts = [(P(x0), P(base))]
    for k in range(n + 1):
        xx = x0 + (x1 - x0) * k / n
        yy = top + 26 * rs.rand() + melt * (40 + 30 * rs.rand())
        pts.append((P(xx), P(yy)))
    pts.append((P(x1), P(base)))
    d.polygon(pts, fill=ICEB + (255,))
    # cara iluminada
    d.polygon([(P(x0), P(base)), pts[1], pts[2], pts[3], (pts[3][0], P(base))], fill=ICEW + (255,))
    for k in range(6):
        cx = x0 + (x1 - x0) * (0.12 + 0.16 * k)
        d.line([P(cx), P(top + 60), P(cx + 20), P(top + 160), P(cx - 10), P(base - 20)], fill=ICED + (200,), width=I(4))
    # gotas cayendo
    for k in range(8):
        cx = x0 + (x1 - x0) * (0.06 + 0.12 * k)
        ph = (t * 1.3 + k * 0.37) % 1.0
        yy = base - 10 + ph * 60
        d.ellipse([P(cx - 7), P(yy - 10), P(cx + 7), P(yy + 10)], fill=ICEB + (int(255 * (1 - ph)),))

def ruler(d, x, ytop, ybot, ticks, lab_fn, col=SNOW):
    d.line([P(x), P(ytop), P(x), P(ybot)], fill=col + (255,), width=I(6))
    for k in range(ticks + 1):
        yy = ybot - (ybot - ytop) * k / ticks
        d.line([P(x - 18), P(yy), P(x + 18), P(yy)], fill=col + (255,), width=I(5))
        lb = lab_fn(k)
        if lb: text(d, (x - 80 if x > 900 else x + 80, yy), lb, 36, col, stroke=0 if col == NAVY else 5)

def tower(d, x, base, floors, fh=40, wdt=220):
    top = base - floors * fh
    d.rectangle([P(x - wdt / 2), P(top), P(x + wdt / 2), P(base)], fill=(70, 86, 110, 255))
    d.rectangle([P(x - wdt / 2), P(top), P(x - wdt / 2 + 18), P(base)], fill=(110, 128, 150, 255))
    for f in range(floors):
        yy = base - (f + 1) * fh + 10
        for j in range(4):
            wx = x - wdt / 2 + 30 + j * 46
            d.rectangle([P(wx), P(yy), P(wx + 28), P(yy + fh - 18)], fill=(255, 226, 150, 230) if (f * 3 + j) % 4 else (40, 52, 70, 255))
    return top

def citycard(img, x, y, name, t, t0, sink):
    a = back((t - t0) / 0.35)
    if a <= 0.01: return
    lay = layer(); d = ImageDraw.Draw(lay)
    f = F(BLACK, 56); tw = d.textlength(name, font=f) / K
    d.rounded_rectangle([P(x - tw / 2 - 40), P(y - 46), P(x + tw / 2 + 40), P(y + 46)], P(22), fill=(255, 255, 255, 245), outline=CORAL + (255,), width=I(5))
    d.text((P(x), P(y)), name, font=f, fill=NAVY + (255,), anchor="mm")
    if sink > 0:
        d.line([P(x - tw / 2 - 30), P(y), P(x - tw / 2 - 30 + (tw + 60) * min(1, sink * 2)), P(y)], fill=CORAL + (255,), width=I(9))
    place(img, lay, x, y, a, 0, 1 - 0.55 * clamp(sink - 0.5))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        polar_bg(img)
        d = ImageDraw.Draw(img, "RGBA")
        sun(d, 840, 560, 70, t)
        glacier(d, -20, 520, 620, 1180, t, melt=0.3 * clamp(t / en(0)), seed=2)
        skyline(d, 0.8, base=1200)
        drips(d, t, 0.5)
        lvl = 1180 - 330 * eo(clamp(t / max(0.6, en(0))))
        water(img, lvl, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, SNOW, stroke=9)
        pill(img, 540, 410, "SE DERRITE TODO EL HIELO", 50, t, 0.0, face=CORAL, fg=WHITE)
        if t > en(0) - 0.8: stamp(img, "¡EL MAR SUBE!", 540, 1240, t, en(0) - 0.8, size=82, rot=-5, face=CORAL)
    elif i == 1:
        polar_bg(img, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.3) / 3.6))
        glacier(d, 120, 960, 560 + 120 * k, 1060, t, melt=k, seed=4)
        text(d, (540, 520 + 120 * k), "GROENLANDIA", 52, NAVY, stroke=0)
        # regla del grosor
        ruler(d, 80, 560, 1060, 3, lambda j: ["", "1 KM", "2 KM", "3 KM"][j], col=NAVY)
        lvl = 1260 - 180 * k
        water(img, lvl, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"MAR +{v:.1f} M", 540, 330, t, st(1) + 0.6, 3.4, 96, SNOW, 7.4)
        text(d, (540, 435), "3 KM DE HIELO", 50, NAVY, stroke=0)
        if u > 4.0: stamp(img, "+7 METROS", 540, 1250, t, st(1) + 4.0, size=84, rot=4, face=CORAL)
    elif i == 2:
        polar_bg(img, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        # perfil gigante de la Antártida: crece hacia arriba
        k = eo(clamp((u - 0.1) / 2.6))
        topy = 1180 - 640 * k
        glacier(d, 60, 1020, topy, 1260, t, melt=0.0, seed=7)
        ruler(d, 1010 - 60, topy, 1260, 5, lambda j: f"{j} KM" if j else "", col=NAVY)
        figure(img, 300, 1240, 0.22, col=CORAL)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (300, 1170), "TÚ", 34, CORAL, stroke=4)
        water(img, 1270, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{v:.1f} KM", 540, 320, t, st(2) + 0.2, 2.6, 120, SNOW, 4.9)
        text(d, (540, 430), "DE HIELO EN LA ANTÁRTIDA", 46, NAVY, stroke=0)
        if u > 3.2: stamp(img, "¡CASI 5 KM!", 540, 1300, t, st(2) + 3.2, size=80, rot=-4, face=CORAL)
    elif i == 3:
        polar_bg(img, 0.25)
        d = ImageDraw.Draw(img, "RGBA")
        # tubo-medidor gigante del nivel del mar
        x0, x1, ytop, ybot = 300, 640, 520, 1200
        d.rounded_rectangle([P(x0 - 12), P(ytop - 12), P(x1 + 12), P(ybot + 12)], P(40), fill=(255, 255, 255, 255))
        d.rounded_rectangle([P(x0), P(ytop), P(x1), P(ybot)], P(32), fill=(220, 236, 248, 255))
        k = eo(clamp((u - 0.4) / 4.0))
        v = 7.4 + (70 - 7.4) * k
        lvl = ybot - (ybot - ytop) * v / 75
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([P(x0), P(lvl), P(x1), P(ybot)], P(32), fill=SEA + (255,))
        for j in range(6):
            yy = lvl + 30 + j * 60
            if yy < ybot - 20: dl.line([P(x0 + 30), P(yy), P(x0 + 120 + 40 * (j % 2)), P(yy)], fill=(120, 200, 240, 120), width=I(4))
        dl.ellipse([P(x0), P(lvl - 14), P(x1), P(lvl + 14)], fill=(80, 170, 220, 255))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        ruler(d, 720, ytop, ybot, 3, lambda j: f"{j * 25} M", col=NAVY)
        lyG = ybot - (ybot - ytop) * 7.4 / 75
        d.line([P(x0 - 40), P(lyG), P(x0), P(lyG)], fill=CORAL + (255,), width=I(5))
        text(d, (170, lyG), "GROENL.", 32, CORAL, stroke=0)
        text(d, (540, 330), f"+{int(round(v))} M", 130, SNOW, stroke=10)
        if u > 1.0: pill(img, 540, 440, "+58 M DE LA ANTÁRTIDA", 46, t, st(3) + 1.0, face=CORAL, fg=WHITE)
        if u > 4.4: stamp(img, "¡CASI 70 M!", 540, 1290, t, st(3) + 4.4, size=72, rot=6, face=CORAL)
    elif i == 4:
        polar_bg(img, 0.45)
        d = ImageDraw.Draw(img, "RGBA")
        base = 1320
        top = tower(d, 540, base, 22, fh=38, wdt=240)
        tower(d, 220, base, 12, fh=38, wdt=170); tower(d, 870, base, 15, fh=38, wdt=190)
        d.rectangle([P(470), P(top - 12), P(610), P(top)], fill=(50, 62, 84, 255))
        k = eo(clamp((u - 0.2) / 2.6))
        lvl = base - (base - top + 30) * k
        figure(img, 560, top - 12, 0.2, col=CORAL, arms=1.0, wave=True, t=t)
        water(img, lvl, t, a=175)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"PISO {int(v)}", 540, 330, t, st(4) + 0.2, 2.6, 104, SNOW, 22)
        if u > 2.8: stamp(img, "¡BAJO EL AGUA!", 540, 440, t, st(4) + 2.8, size=74, rot=-4, face=CORAL)
    elif i == 5:
        polar_bg(img, 0.6)
        d = ImageDraw.Draw(img, "RGBA")
        put_sphere(img, 540, 900, 300, 1.2 + t * 0.25, "earth")
        k = eo(clamp((u - 0.2) / 5.0))
        lay = layer(); dl = ImageDraw.Draw(lay)
        glow(dl, 540, 900, 330, (60, 160, 230), int(90 * k), 6)
        img.alpha_composite(lay)
        names = ["FLORIDA", "LONDRES", "VENECIA", "BUENOS AIRES"]
        pos = [(300, 600), (780, 760), (300, 1040), (760, 1200)]
        for j, (nm, (x, y)) in enumerate(zip(names, pos)):
            t0 = st(5) + 0.3 + j * 0.75
            citycard(img, x, y, nm, t, t0, clamp((t - t0 - 0.5) / 0.6))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "CIUDADES DE LA COSTA", 64, SNOW, stroke=8)
        if u > 4.0: stamp(img, "¡DESAPARECEN!", 540, 1300, t, st(5) + 4.0, size=80, rot=4, face=CORAL)
    elif i == 6:
        polar_bg(img, 0.8)
        d = ImageDraw.Draw(img, "RGBA")
        # colina con casa: el agua sube hasta casi tocarla
        d.polygon([(P(-20), P(1380)), (P(200), P(1000)), (P(540), P(820)), (P(880), P(1000)), (P(1100), P(1380))], fill=(70, 130, 90, 255))
        d.polygon([(P(380), P(880)), (P(540), P(820)), (P(700), P(880))], fill=(100, 160, 110, 255))
        house(d, 540, 820, 0.9)
        lvl = 1200 - 120 * eo(clamp(u / 2.5))
        water(img, lvl, t)
        d = ImageDraw.Draw(img, "RGBA")
        ruler(d, 110, 600, 1180, 2, lambda j: ["0 M", "35 M", "70 M"][j], col=SNOW)
        text(d, (540, 320), "¿A CUÁNTOS METROS", 82, SNOW, stroke=9)
        text(d, (540, 425), "SOBRE EL MAR VIVES TÚ?", 66, SUNY, stroke=8)
        if t < en(6) - 1.5: pill(img, 540, 1260, "DIME EL NÚMERO", 66, t, st(6) + 0.6, face=SUNY, fg=INK)
        else: pill(img, 540, 1260, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 4.0, st(2) + 3.2, st(3) + 4.4, st(4) + 2.8, st(5) + 4.0]
