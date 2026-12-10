# NEPTUNO (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Paleta: azul cobalto / índigo profundo con acentos magenta y blanco-diamante
# (distinto del azul petróleo + auroras verdes de Antártida y del ámbar de Júpiter)
COB = (40, 90, 255); ICE = (170, 215, 255); MAG = (255, 70, 190); DIA = (235, 250, 255); IND = (24, 16, 70); PINK = (255, 150, 220)

# --- textura de Neptuno (bandas azules, nubes blancas, mancha oscura) ---
def _nep_tex(w=512, h=256):
    r = np.random.RandomState(7)
    n = np.asarray(Image.fromarray((r.rand(h // 16, w // 16) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    lat = np.linspace(90, -90, h)[:, None] + 0 * n
    lon = np.linspace(0, 360, w)[None, :] + 0 * n
    b = np.sin(np.radians(lat) * 8 + n * 1.6)
    col = np.stack([40 + 22 * b + 20 * n, 95 + 30 * b + 25 * n, 215 + 30 * b], -1)
    # nubes blancas alargadas
    cl = np.clip((np.abs(np.sin(np.radians(lat) * 5 + 1.2)) - 0.9) * 10, 0, 1) * np.clip((n - 0.5) * 5, 0, 1) * 0.8
    col = col * (1 - cl[..., None]) + np.array([225, 240, 255.0]) * cl[..., None]
    spot = ((lat + 20) ** 2 / 60 + (lon - 150) ** 2 / 500) < 1
    col = np.where(spot[..., None], np.array([18, 30, 110.0]), col)
    edge = (((lat + 20) ** 2 / 60 + (lon - 150) ** 2 / 500) < 1.6) & ~spot & (lat < -22)
    col = np.where(edge[..., None], col * 0.4 + np.array([220, 235, 255.0]) * 0.6, col)
    col = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2)), float)
    return np.clip(col, 0, 255)
TEX["neptune"] = _nep_tex()

def neptune(img, x, y, R, t, light=(-0.5, -0.4, 0.77)):
    put_sphere(img, x, y, R, t * 0.25, kind="neptune", atmo=(110, 170, 255), light=light)

def diamond(img, x, y, s, rot=0, a=255, sparkle=0.0):
    """gema facetada brillante"""
    lay = Image.new("RGBA", (I(240 * s) + 4, I(240 * s) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = lay.width / 2
    def p(px, py): return (c + P(px * s), c + P(py * s))
    top = [p(-70, -30), p(-40, -62), p(40, -62), p(70, -30)]
    tip = p(0, 80)
    d.polygon(top, fill=(200, 235, 255, a))
    d.polygon([p(-40, -62), p(0, -30), p(40, -62)], fill=(255, 255, 255, a))
    d.polygon([p(-70, -30), p(-40, -62), p(-20, -30)], fill=(150, 210, 255, a))
    d.polygon([p(70, -30), p(40, -62), p(20, -30)], fill=(255, 200, 240, a))
    d.polygon([p(-70, -30), p(-20, -30), tip], fill=(110, 170, 255, a))
    d.polygon([p(-20, -30), p(20, -30), tip], fill=(230, 245, 255, a))
    d.polygon([p(20, -30), p(70, -30), tip], fill=(200, 120, 255, a))
    d.line([p(-70, -30), p(70, -30)], fill=(255, 255, 255, a), width=max(1, I(3 * s)))
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    dd = ImageDraw.Draw(img, "RGBA")
    glow(dd, x, y, 60 * s, PINK if int(x) % 2 else ICE, int(80 * a / 255), 5)
    img.alpha_composite(lay, (int(P(x) - lay.width / 2), int(P(y) - lay.height / 2)))
    if sparkle > 0:
        sx, sy = x - 25 * s, y - 40 * s; L_ = 55 * s * sparkle
        dd = ImageDraw.Draw(img, "RGBA")
        dd.line([P(sx - L_), P(sy), P(sx + L_), P(sy)], fill=(255, 255, 255, 230), width=I(4))
        dd.line([P(sx), P(sy - L_), P(sx), P(sy + L_)], fill=(255, 255, 255, 230), width=I(4))

def diamond_rain(img, t, n=14, speed=520, seed=4, s0=0.35, s1=0.8, y0=240, y1=1360):
    r = np.random.RandomState(seed)
    for k in range(n):
        x = 80 + r.rand() * 920; sp = speed * (0.7 + 0.6 * r.rand()); s = s0 + (s1 - s0) * r.rand()
        y = y0 + (r.rand() * (y1 - y0) + t * sp) % (y1 - y0 + 200) - 100
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(x), P(y - 160 * s), P(x), P(y - 40 * s)], fill=(200, 220, 255, 90), width=I(6 * s))
        diamond(img, x, y, s, rot=25 * math.sin(t * 2 + k), sparkle=max(0, math.sin(t * 6 + k * 1.3)))

def storm_bg(img, t, dark=0.0, speed=1.0):
    """atmósfera de Neptuno vista desde dentro: bandas azul-índigo que corren de lado"""
    w, h = 270, 480
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    warp = 0.04 * np.sin(x * 6 - t * 2.5 * speed + y * 9) + 0.02 * np.sin(x * 19 - t * 4 * speed)
    v = np.sin((y + warp) * 30) * 0.5 + 0.5
    v2 = np.sin((y + warp * 1.5) * 75 + x * 4 - t * 3 * speed) * 0.5 + 0.5
    m = 0.6 * v + 0.4 * v2
    c0 = np.array([20, 40, 140.0]); c1 = np.array([60, 120, 245.0]); c2 = np.array([170, 210, 255.0])
    col = np.where(m[..., None] > 0.6, c1 + (c2 - c1) * ((m[..., None] - 0.6) / 0.4), c0 + (c1 - c0) * (m[..., None] / 0.6))
    dk = np.array([10, 6, 30.0]); col = col * (1 - dark) + dk * dark
    vign = 1 - 0.45 * ((x - 0.5) ** 2 * 2 + (y - 0.5) ** 2 * 1.2)
    a = np.clip(col * vign[..., None], 0, 255).astype("uint8")
    img.paste(Image.fromarray(a).resize((W * K, H * K), Image.BICUBIC).convert("RGBA"), (0, 0))

def streaks(img, t, n=16, speed=2600, col=(220, 235, 255), seed=2, a=150):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(seed)
    for k in range(n):
        y = 260 + r.rand() * 1100; ln = 200 + 400 * r.rand(); sp = speed * (0.6 + 0.8 * r.rand())
        x = (r.rand() * 2000 + t * sp) % 2000 - 500
        dl.rounded_rectangle([P(x), P(y - 5), P(x + ln), P(y + 5)], P(5), fill=col + (a,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(3))))

def frost(img, k):
    """escarcha que invade los bordes"""
    if k <= 0: return
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA"); r = np.random.RandomState(9)
    for j in range(60):
        side = j % 4; L_ = 60 + 200 * r.rand() * k
        if side == 0: x, y = r.rand() * W, 250
        elif side == 1: x, y = r.rand() * W, 1360
        elif side == 2: x, y = 0, 250 + r.rand() * 1110
        else: x, y = W, 250 + r.rand() * 1110
        ang = math.atan2(860 - y, 540 - x) + (r.rand() - 0.5) * 1.2
        x2, y2 = x + math.cos(ang) * L_, y + math.sin(ang) * L_
        dl.line([P(x), P(y), P(x2), P(y2)], fill=(225, 245, 255, 200), width=I(5))
        for b in (0.4, 0.7):
            bx, by = x + (x2 - x) * b, y + (y2 - y) * b
            for sg in (-1, 1):
                aa = ang + sg * 0.7
                dl.line([P(bx), P(by), P(bx + math.cos(aa) * L_ * 0.3), P(by + math.sin(aa) * L_ * 0.3)], fill=(225, 245, 255, 170), width=I(3))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(1))))

def light_beam(img, x0, y0, x1, y1, f, t):
    d = ImageDraw.Draw(img, "RGBA")
    xs, ys = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
    d.line([P(x0), P(y0), P(xs), P(ys)], fill=(255, 240, 180, 120), width=I(10))
    glow(d, xs, ys, 26, (255, 235, 150), 200, 6)
    d.ellipse([P(xs - 12), P(ys - 12), P(xs + 12), P(ys + 12)], fill=(255, 255, 235, 255))

def cake(d, x, y, s, t, lit=1.0):
    d.rounded_rectangle([P(x - 170 * s), P(y - 60 * s), P(x + 170 * s), P(y + 90 * s)], P(24 * s), fill=(250, 120, 200, 255))
    d.rounded_rectangle([P(x - 130 * s), P(y - 160 * s), P(x + 130 * s), P(y - 50 * s)], P(20 * s), fill=(255, 190, 230, 255))
    for k in range(7):
        xx = x - 150 * s + k * 50 * s
        d.ellipse([P(xx - 18 * s), P(y - 70 * s), P(xx + 18 * s), P(y - 30 * s)], fill=(255, 255, 255, 255))
    d.rounded_rectangle([P(x - 12 * s), P(y - 250 * s), P(x + 12 * s), P(y - 160 * s)], P(6 * s), fill=ICE + (255,))
    if lit > 0:
        fl = 1 + 0.15 * math.sin(t * 20)
        glow(d, x, y - 275 * s, 40 * s, (255, 200, 80), int(150 * lit), 5)
        d.ellipse([P(x - 14 * s), P(y - 305 * s * fl), P(x + 14 * s), P(y - 252 * s)], fill=(255, 210, 90, int(255 * lit)))
    d.rounded_rectangle([P(x - 220 * s), P(y + 85 * s), P(x + 220 * s), P(y + 105 * s)], P(10 * s), fill=(230, 235, 255, 255))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 3, 0.25)
        neptune(img, 540, 1360, 660, t, light=(0.5, -0.5, 0.7))
        diamond_rain(img, t, n=9, speed=420, seed=11, s0=0.3, s1=0.6, y0=560, y1=1250)
        k = eo(clamp(t / (en(0) - 0.6)))
        ax, ay = 300 + 220 * k, 560 + 200 * k
        astronaut(img, ax, ay, 0.4, rot=20 - 25 * k + 8 * math.sin(t * 3), arms=0.95, legs=0.6, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "SUPONGAMOS QUE…", 82, ICE, stroke=8)
        pill(img, 220, 430, "PARTE 1", 54, t, 0.2, face=MAG, fg=WHITE)
        pill(img, 820, 430, "NEPTUNO", 54, t, 0.5, face=COB, fg=WHITE)
        diamond(img, 860, 640, 0.9, rot=-12, sparkle=0.5 + 0.5 * math.sin(t * 5))
        if t > en(0) - 1.0: stamp(img, "¡LLUEVEN DIAMANTES!", 540, 1250, t, en(0) - 1.0, size=74, face=MAG, rot=-5)
    elif i == 1:
        sky(img, t, 4, 0.45)
        d = ImageDraw.Draw(img, "RGBA")
        sun(d, 170, 740, 120, t)
        neptune(img, 920, 740, 105, t)
        f = clamp((u - 0.3) / 3.6)
        light_beam(img, 290, 740, 815, 740, eo(f), t)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(1, 8):
            xx = 290 + k * 65.6
            d.line([P(xx), P(720), P(xx), P(760)], fill=(255, 255, 255, 120), width=I(3))
        text(d, (170, 910), "SOL", 44, (255, 220, 120))
        text(d, (920, 900), "NEPTUNO", 44, ICE)
        counter(d, lambda v: f"{v:,.0f} MILLONES DE KM".replace(",", ","), 540, 420, t, st(1) + 0.2, 2.0, 66, ICE, 4500)
        hrs = 4 * eo(clamp((u - 0.3) / 3.6))
        timechip(img, f"LUZ: {hrs:.1f} HORAS", t, st(1) + 0.5, y=1060, col=YEL)
        if u > 3.9: stamp(img, "¡4 HORAS DE VIAJE DE LA LUZ!", 540, 1270, t, st(1) + 3.9, size=52, face=COB, rot=4)
    elif i == 2:
        storm_bg(img, t, 0.25, 0.6)
        ck = eo(clamp((u - 0.2) / 2.0))
        x = 380 + 15 * math.sin(t * 9 * ck)
        glow2(img, x, 820, 160, ICE, int(80 * ck))
        astronaut(img, x, 820, 0.62, rot=4 * math.sin(t * 25) * ck, arms=0.3, legs=0.3, t=t, suitc=(int(236 - 40 * ck), int(238 - 10 * ck), 250))
        frost(img, ck)
        d = ImageDraw.Draw(img, "RGBA")
        thermo(d, 870, 760, 0.9 - 0.85 * ck, "", ICE)
        counter(d, lambda v: f"-{int(v)} °C", 540, 400, t, st(2) + 0.2, 2.0, 130, ICE, 214)
        if u > 2.6: stamp(img, "¡CONGELADO AL INSTANTE!", 540, 1280, t, st(2) + 2.6, size=58, face=COB, rot=-4)
    elif i == 3:
        storm_bg(img, t, 0.15, 3.0)
        streaks(img, t, 22, 2800)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, 12, ICE, dirx=1, a=110)
        px = (u * 380) % 1400 - 200
        astronaut(img, px, 720 + 60 * math.sin(t * 4), 0.55, rot=t * 400, arms=0.95, legs=0.85, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} km/h", 540, 400, t, st(3) + 0.2, 2.0, 120, YEL, 2000)
        # comparación de barras
        bk = eo(clamp((u - 1.2) / 1.2))
        d.rounded_rectangle([P(110), P(950), P(970), P(1220)], P(28), fill=(8, 10, 40, 215))
        text(d, (150, 1000), "RÉCORD EN LA TIERRA: ~400 km/h", 46, WHITE, anchor="lm", stroke=4)
        d.rounded_rectangle([P(150), P(1035), P(150 + 156 * bk), P(1075)], P(16), fill=GREEN + (255,))
        text(d, (150, 1125), "NEPTUNO: +2,000 km/h", 46, PINK, anchor="lm", stroke=4)
        d.rounded_rectangle([P(150), P(1160), P(150 + 780 * bk), P(1200)], P(16), fill=MAG + (255,))
        if u > 3.0: stamp(img, "¡LOS MÁS RÁPIDOS!", 540, 1310, t, st(3) + 3.0, size=66, face=MAG, rot=4)
    elif i == 4:
        sky(img, t, 3, 0.35)
        neptune(img, 540, 1500, 520, t)
        d = ImageDraw.Draw(img, "RGBA")
        yrs = int(165 * eo(clamp((u - 0.3) / 2.6)))
        cake(d, 540, 930, 1.15, t, lit=1.0)
        text(d, (540, 420), f"{yrs} AÑOS", 130, YEL, stroke=8)
        text(d, (540, 540), "PARA CUMPLIR 1 AÑO", 52, ICE, stroke=6)
        if u > 3.1: stamp(img, "¡NUNCA CUMPLIRÍAS 1!", 540, 1280, t, st(4) + 3.1, size=66, face=MAG, rot=-4)
    elif i == 5:
        dk = clamp(u / 2.0)
        storm_bg(img, t, 0.55 + 0.35 * dk, 0.8)
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        glow(dl, 470, 900, 380, (120, 40, 200), int(120 * dk), 7)
        img.alpha_composite(lay)
        diamond_rain(img, t, n=12, speed=480, seed=5, s0=0.45, s1=0.95)
        diamond(img, 470, 860, 1.6 * eo(clamp((u - 2.2) / 0.6)) + 0.01, rot=8 * math.sin(t * 2), sparkle=0.5 + 0.5 * math.sin(t * 7))
        depth_gauge(img, 8000 * eo(clamp(u / 2.4)), 8000, unit="km", col=PINK, x=980, y0=380, y1=1180)
        if u > 0.6: pill(img, 470, 400, "PRESIÓN BRUTAL", 54, t, st(5) + 0.6, face=MAG, fg=WHITE)
        if u > 3.0: stamp(img, "¡LLUVIA DE DIAMANTES!", 540, 1300, t, st(5) + 3.0, size=64, face=COB, rot=4)
    elif i == 6:
        sky(img, t, 4, 0.3)
        neptune(img, 540, 1330, 380, t, light=(-0.4, -0.5, 0.77))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 360), "¿CUÁNTOS DIAMANTES", 80, WHITE, stroke=8)
        text(d, (540, 460), "TE TRAERÍAS?", 92, PINK, stroke=8)
        for k, (dx, dy, s) in enumerate(((-170, 720, 0.8), (0, 680, 1.1), (170, 720, 0.8), (-85, 800, 0.7), (85, 800, 0.7))):
            pk = eo(clamp((u - 0.3 - k * 0.15) / 0.4))
            if pk > 0: diamond(img, 540 + dx, dy, s * pk, rot=10 * math.sin(t * 2 + k), sparkle=max(0, math.sin(t * 5 + k)))
        if u > 1.0: pill(img, 540, 960, "DIME EL NÚMERO 👇".replace(" 👇", ""), 54, t, st(6) + 1.0, face=YEL)
        if t > en(6) - 1.5: pill(img, 540, 1090, "SÍGUEME · PARTE 2", 62, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 1.0, st(1) + 3.9, st(2) + 2.6, st(3) + 3.0, st(4) + 3.1, st(5) + 3.0]
