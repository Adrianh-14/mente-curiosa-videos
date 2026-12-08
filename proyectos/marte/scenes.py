# MARTE (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
MR = (196, 92, 52); MR_D = (128, 52, 30); MR_L = (232, 140, 90); DUST = (214, 150, 95)

def _mars_tex(w=512, h=256, seed=11):
    r = np.random.RandomState(seed); n = np.zeros((h, w))
    for sc, amp in ((8, 1.0), (16, 0.5), (32, 0.25), (64, 0.12), (128, 0.06)):
        small = r.rand(max(2, h * sc // w), sc)
        n += amp * np.asarray(Image.fromarray((small * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    n /= 1.93
    lat = np.linspace(90, -90, h)[:, None] + 0 * n
    dark = np.clip((0.46 - n) * 5, 0, 1)[..., None]
    col = np.stack([175 + 70 * n, 80 + 45 * n, 40 + 25 * n], -1)
    col = col * (1 - dark * 0.45) + np.array([95, 45, 30.0]) * dark * 0.45
    ice = (np.abs(lat) > 78 + 5 * n)
    col = np.where(ice[..., None], np.array([240, 236, 230.0]), col)
    return np.clip(col, 0, 255)
TEX["mars"] = _mars_tex()

def mars(img, x, y, R, t, light=(-0.55, -0.35, 0.76)):
    put_sphere(img, x, y, R, t * 0.05, kind="mars", atmo=(240, 150, 100), light=light)

def space_bg(img, t, v=0, dark=0.4):
    sky(img, t, v, dark)
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    for k in range(12):
        y0 = 1000 + k * 80
        dl.rectangle([0, P(y0), P(W), P(y0 + 80)], fill=(4, 4, 10, min(255, 60 + k * 18)))
    img.alpha_composite(lay)

def mars_sky(img, top, bot, night=0.0):
    Wp, Hp = W * K, H * K
    y = np.linspace(0, 1, Hp)[:, None]
    f = np.clip((y - 0.1) / 0.55, 0, 1)[..., None]
    arr = np.array(top, float) * (1 - f) + np.array(bot, float) * f + np.zeros((1, Wp, 1))
    if night > 0: arr = arr * (1 - night) + np.array([6, 6, 16.0]) * night
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA"), (0, 0))

def mars_ground(img, t, y0=1120, seed=4, frost=0.0, night=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    def sh(c, f): return tuple(int(v * f * (1 - 0.55 * night)) for v in c)
    # montañas lejanas
    pts = [(0, P(H))] + [(P(x), P(y0 - 70 - 60 * abs(math.sin(x / 260 + seed)) - 25 * math.sin(x / 70))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=sh(MR_D, 1.0) + (255,))
    pts = [(0, P(H))] + [(P(x), P(y0 + 14 * math.sin(x / 150 + seed) + 7 * math.sin(x / 37))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=sh(MR, 1.0) + (255,))
    r = np.random.RandomState(seed)
    for k in range(16):
        x = r.rand() * W; y = y0 + 40 + r.rand() * 360; s = 14 + 40 * r.rand() * (0.5 + (y - y0) / 380)
        d.ellipse([P(x - s * 1.3), P(y - s * 0.2), P(x + s * 1.3), P(y + s * 0.45)], fill=sh(MR_D, 0.8) + (150,))
        d.chord([P(x - s), P(y - s), P(x + s), P(y + s * 0.5)], 180, 360, fill=sh(MR_D, 1.15) + (255,))
        d.chord([P(x - s * 0.8), P(y - s * 0.9), P(x + s * 0.2), P(y)], 180, 300, fill=sh(MR_L, 1.0) + (255,))
    if frost > 0:
        for k in range(45):
            x = r.rand() * W; y = y0 + 20 + r.rand() * 400
            d.ellipse([P(x - 7), P(y - 3), P(x + 7), P(y + 3)], fill=(200, 230, 255, int(220 * frost)))

def sun_dot(img, x, y, r, blue=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    gc = (int(255 * (1 - blue) + 90 * blue), int(220 * (1 - blue) + 170 * blue), int(160 * (1 - blue) + 255 * blue))
    for k in range(9, 0, -1):
        rr = r * (1 + k * (0.5 + 1.2 * blue))
        dl.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=gc + (int(30 + 6 * blue * 10),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(r * 0.5 + 6))))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 250, 235, 255))

def bar(img, y, label, txt, frac, col, t, t0):
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    f = eo(clamp((t - t0) / 1.2))
    text(d, (110, y - 76), label, 60, WHITE, anchor="lm")
    d.rounded_rectangle([P(110), P(y - 34), P(970), P(y + 42)], P(38), fill=(10, 10, 22, 255), outline=(255, 255, 255, 80), width=I(3))
    d.rounded_rectangle([P(110), P(y - 34), P(110 + 860 * max(0.06, frac * f)), P(y + 42)], P(38), fill=col + (255,))
    text(d, (970, y - 76), txt, 60, col, anchor="rm")

def trajectory(d, t, k):
    x0, y0, x1, y1 = 230, 860, 850, 600
    for j in range(26):
        f = j / 25
        if f > k: break
        x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f - 230 * math.sin(f * math.pi)
        d.ellipse([P(x - 6), P(y - 6), P(x + 6), P(y + 6)], fill=(255, 255, 255, 200))
    f = k; x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f - 230 * math.sin(f * math.pi)
    return x, y

def mountain(d, x, base, h, w, col, snow=False, label="", lab_col=WHITE):
    d.polygon([(P(x - w), P(base)), (P(x - w * 0.12), P(base - h)), (P(x + w * 0.12), P(base - h)), (P(x + w), P(base))], fill=(18, 14, 20, 255))
    d.polygon([(P(x - w + 8), P(base)), (P(x - w * 0.12 + 4), P(base - h + 8)), (P(x + w * 0.12 - 4), P(base - h + 8)), (P(x + w - 8), P(base))], fill=col + (255,))
    d.polygon([(P(x + w * 0.12 - 4), P(base - h + 8)), (P(x + w - 8), P(base)), (P(x + w * 0.2), P(base))], fill=_shade(col, 0.75) + (255,))
    if snow:
        d.polygon([(P(x - w * 0.12 - 10), P(base - h + 30)), (P(x - w * 0.12 + 4), P(base - h + 8)), (P(x + w * 0.12 - 4), P(base - h + 8)), (P(x + w * 0.12 + 14), P(base - h + 30))], fill=(245, 248, 255, 255))
    if label: text(d, (x, base - h - 50), label, 50, lab_col, stroke=6)

def follow_pill(img, t, t0):
    pill(img, 540, 1250, "→ SÍGUEME · PARTE 2 MAÑANA", 40, t, t0, face=CYAN)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        space_bg(img, t, 0, 0.2)
        mars(img, 540, 1240, 440, t, light=(0.5, -0.6, 0.65))
        k = eo(clamp(t / (en(0) - 0.8)))
        cx, cy = 760 - 200 * k, 560 + 250 * k
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, cx, cy + 40, 40 + 30 * k, (255, 150, 60), int(110 * k))
        capsule(d, cx, cy, 0.7, heat=k)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 220, 470, "PARTE 1", 58, t, 0.3, face=RED, fg=WHITE)
        pill(img, 220, 570, "MARTE", 58, t, 0.8, face=MR_L)
        follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡ATERRIZA!", 700, 1080, t, en(0) - 0.8, size=80, rot=-6)
    elif i == 1:
        if u < 2.7:
            space_bg(img, t, 1, 0.3)
            put_sphere(img, 230, 860, 120, t * 0.2, kind="earth", light=(0.6, -0.4, 0.7))
            mars(img, 850, 600, 95, t, light=(-0.6, -0.3, 0.75))
            k = eo(clamp((u - 0.2) / 2.2))
            x, y = trajectory(d, t, k)
            d = ImageDraw.Draw(img, "RGBA")
            glow(d, x, y, 34, CYAN, 120); capsule(d, x, y, 0.42)
            text(d, (230, 1030), "TIERRA", 48, CYAN); text(d, (850, 750), "MARTE", 48, MR_L)
            timechip(img, "~7 MESES DE VIAJE", t, st(1) + 0.3, y=430, col=YEL)
        else:
            mars_sky(img, (190, 140, 100), (235, 190, 140))
            sun_dot(img, 860, 420, 26)
            mars_ground(img, t, 1140)
            jk = abs(math.sin((u - 2.7) * 2.2))
            astronaut(img, 330, 990 - 230 * jk, 0.5, arms=0.95, legs=0.6 * jk, t=t)
            d = ImageDraw.Draw(img, "RGBA")
            pill(img, 540, 400, "80 KG EN LA TIERRA", 50, t, st(1) + 2.8, face=CYAN)
            counter(d, lambda v: f"{int(round(80 - v))} KG", 770, 640, t, st(1) + 3.2, 1.4, 130, YEL, 50)
            if u > 4.4: stamp(img, "¡SALTAS 2.6 VECES MÁS!", 540, 1310, t, st(1) + 4.4, size=58, rot=-4)
    elif i == 2:
        mars_sky(img, (190, 140, 100), (235, 190, 140))
        sun_dot(img, 880, 380, 24)
        mars_ground(img, t, 1180, seed=7)
        astronaut(img, 820, 1060, 0.48, arms=0.3, legs=0.2, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 380, "AIRE: 95% CO₂", 56, t, st(2) + 0.2, face=RED, fg=WHITE)
        bar(img, 600, "TIERRA", "100%", 1.0, CYAN, t, st(2) + 1.0)
        bar(img, 820, "MARTE", "<1%", 0.01, MR_L, t, st(2) + 2.0)
        if u > 3.3: stamp(img, "¡NO PUEDES RESPIRAR!", 540, 1310, t, st(2) + 3.3, size=62, rot=4)
    elif i == 3:
        nk = eo(clamp(u / 1.2))
        mars_sky(img, (190, 140, 100), (235, 190, 140), night=0.85 * nk)
        if nk > 0.3:
            stl = layer(); ds = ImageDraw.Draw(stl, "RGBA"); r = np.random.RandomState(9)
            for k in range(110):
                x, y = r.rand() * W, 250 + r.rand() * 750; rr = 1.5 + 3 * r.rand() ** 3
                ds.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(255, 255, 255, int(200 * nk * (0.6 + 0.4 * math.sin(t * 3 + k)))))
            img.alpha_composite(stl)
        ck = eo(clamp((u - 0.6) / 2.2))
        mars_ground(img, t, 1150, seed=2, frost=ck, night=nk)
        astronaut(img, 760 + 3 * math.sin(t * 40) * ck, 1040, 0.5, arms=0.2, legs=0.05, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        thermo(d, 180, 760, 0.85 - 0.75 * ck, "", CYAN)
        counter(d, lambda v: f"-{int(v)} °C", 600, 560, t, st(3) + 0.4, 2.2, 130, CYAN, 153)
        if u > 2.9: pill(img, 600, 760, "ANTÁRTIDA: -89 °C", 46, t, st(3) + 2.9, face=WHITE)
        if u > 3.8: stamp(img, "¡MÁS FRÍO!", 540, 1310, t, st(3) + 3.8, size=80, rot=-5)
    elif i == 4:
        space_bg(img, t, 2, 0.35)
        mars(img, 540, 800, 330, t)
        k = eo(clamp((u - 0.4) / 2.6))
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        r = np.random.RandomState(3)
        for j in range(70):
            a = r.rand() * 6.283; rr = 330 * math.sqrt(r.rand())
            if r.rand() > k * 1.15: continue
            x = 540 + math.cos(a) * rr * 0.98 + 20 * math.sin(t * 2 + j); y = 800 + math.sin(a) * rr * 0.98
            s = 60 + 70 * r.rand()
            dl.ellipse([P(x - s), P(y - s * 0.6), P(x + s), P(y + s * 0.6)], fill=DUST + (int(235 * k),))
        lay = lay.filter(ImageFilter.GaussianBlur(P(9)))
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse([P(540 - 332), P(800 - 332), P(540 + 332), P(800 + 332)], fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)}% CUBIERTO", 540, 380, t, st(4) + 0.4, 2.6, 92, YEL, 100)
        if u > 3.1: stamp(img, "¡TODO EL PLANETA!", 540, 1300, t, st(4) + 3.1, size=70, rot=4)
    elif i == 5:
        if u < 3.2:
            mars_sky(img, (190, 140, 100), (235, 190, 140))
            sun_dot(img, 900, 360, 22)
            d = ImageDraw.Draw(img, "RGBA")
            k1 = eo(clamp((u + 0.25) / 0.9)); k2 = eo(clamp((u - 0.3) / 1.3))
            if k1 > 0: mountain(d, 220, 1250, 220 * k1, 150, (110, 120, 140), snow=True, label="EVEREST" if k1 > 0.9 else "")
            if k2 > 0: mountain(d, 680, 1250, 640 * k2, 340, MR, label="MONTE OLIMPO" if k2 > 0.9 else "", lab_col=YEL)
            d.rectangle([0, P(1250), P(W), P(1380)], fill=MR_D + (255,))
            if u > 2.2: pill(img, 540, 380, "×3 MÁS ALTO", 58, t, st(5) + 2.2, face=YEL)
        else:
            bk = eo(clamp((u - 3.2) / 1.2))
            mars_sky(img, (40, 30, 50), (150 - 40 * bk, 110, 110 + 30 * bk))
            sun_dot(img, 540, 1050 + 40 * bk, 30, blue=0.4 + 0.6 * bk)
            mars_ground(img, t, 1150, seed=6, night=0.5)
            astronaut(img, 260, 1060, 0.45, arms=0.5, legs=0.2, t=t, rot=4)
            if u > 4.0: stamp(img, "¡ATARDECER AZUL!", 540, 1310, t, st(5) + 4.0, size=72, face=(50, 120, 230), rot=-4)
    elif i == 6:
        space_bg(img, t, 0, 0.2)
        mars(img, 540, 730, 260, t, light=(0.55, -0.6, 0.6))
        pill(img, 540, 410, "¿TÚ VIVIRÍAS AQUÍ?", 56, t, st(6) + 0.2, face=YEL)
        share_plane(img, t, st(6) + 1.6, y=1040)
        if t > en(6) - 1.8: pill(img, 540, 1320, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.8, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 4.4, st(2) + 3.3, st(3) + 3.8, st(4) + 3.1, st(5) + 4.0]
