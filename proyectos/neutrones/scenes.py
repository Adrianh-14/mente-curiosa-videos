# ESTRELLA DE NEUTRONES — "Supongamos que…" Parte 1 (se ejecuta dentro de engine/viral.py)
# Paleta: vacío negro-azulado con nebulosa violeta eléctrico, estrella blanco-cian, haces cian y acentos dorados
CYAN = (90, 230, 255); VIOLET = (150, 90, 255); GOLD = (255, 200, 80); ICE = (220, 245, 255)
HOT = (255, 90, 120); DEEP = (4, 4, 16)

def _ntex(w=512, h=256):
    r = np.random.RandomState(7)
    n = np.asarray(Image.fromarray((r.rand(16, 32) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    n2 = np.asarray(Image.fromarray((r.rand(64, 128) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
    col = np.stack([150 + 70 * n + 30 * n2, 225 + 30 * n, 255 + 0 * n], -1)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for (cx, cy) in ((w * 0.25, h * 0.15), (w * 0.75, h * 0.85)):  # polos magnéticos calientes
        g = np.exp(-(((xx - cx) / (w * 0.05)) ** 2 + ((yy - cy) / (h * 0.08)) ** 2))
        col = col * (1 - g[..., None]) + np.array([255, 255, 255.0]) * g[..., None]
    return np.clip(col, 0, 255)
TEX["neutron"] = _ntex()

_VB = {}
def void(img, seed=1, hue=0, dark=0.0):
    key = (seed, hue)
    if key not in _VB:
        w, h = 270, 480
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        arr = np.zeros((h, w, 3)) + np.array(DEEP, float)
        r = np.random.RandomState(40 + seed)
        cols = [(80, 30, 160), (20, 90, 150), (110, 20, 120)] if hue == 0 else [(20, 60, 140), (60, 20, 130), (10, 100, 130)]
        for k in range(5):
            cx, cy = r.rand() * w, r.rand() * h; rr = 40 + r.rand() * 90
            g = np.exp(-(((xx - cx) ** 2 + ((yy - cy) * 0.7) ** 2) / (rr ** 2)))
            arr += g[..., None] * np.array(cols[k % 3], float) * (0.45 + 0.4 * r.rand())
        n = np.asarray(Image.fromarray((r.rand(30, 17) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        arr *= (0.65 + 0.6 * n)[..., None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(sl)
        for k in range(380):
            sx, sy = r.rand() * W * K, r.rand() * H * K; m = r.rand() ** 5; rad = 1.2 + 5 * m
            tint = [(255, 255, 255), (190, 230, 255), (230, 200, 255)][k % 3]
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (int(80 + 170 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _VB[key] = im
    img.paste(_VB[key], (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))

def beams(img, cx, cy, ang, L=900, wdt=0.13, a=150, col=CYAN):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    for s in (1, -1):
        base = ang + (0 if s == 1 else math.pi)
        for k, (ww, aa) in enumerate(((wdt * 1.8, a * 0.35), (wdt, a * 0.6), (wdt * 0.4, a))):
            p1 = (cx + math.cos(base - ww) * L, cy + math.sin(base - ww) * L)
            p2 = (cx + math.cos(base + ww) * L, cy + math.sin(base + ww) * L)
            d.polygon([(P(cx), P(cy)), (P(p1[0]), P(p1[1])), (P(p2[0]), P(p2[1]))], fill=col + (int(aa),))
    lay = lay.filter(ImageFilter.GaussianBlur(P(6)))
    img.alpha_composite(lay)

def field_lines(img, cx, cy, R, t, a=120):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    for k in range(1, 5):
        s = R * (1.4 + k * 0.55)
        for side in (1, -1):
            pts = []
            for j in range(41):
                th = -math.pi / 2 + math.pi * j / 40
                rr = s * math.cos(th) ** 2
                pts.append((P(cx + side * rr * math.cos(th) * 1.0), P(cy + rr * math.sin(th))))
            d.line(pts, fill=VIOLET + (int(a * (1 - k * 0.15) * (0.7 + 0.3 * math.sin(t * 3 + k))),), width=I(4))
    img.alpha_composite(lay)

def nstar(img, cx, cy, R, t, beam=True, spin=1.0, L=1000):
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, cx, cy, R * 2.2, VIOLET, 70)
    glow(d, cx, cy, R * 1.4, CYAN, 140)
    if beam: beams(img, cx, cy, -1.2 + t * 1.6 * spin, L)
    put_sphere(img, cx, cy, R, t * 2.5 * spin, "neutron", light=(-0.3, -0.3, 0.9), atmo=(150, 220, 255))

def scale_box(d, x, y, crush, txt):
    # báscula: plataforma, cuerpo y pantalla
    dy = 60 * crush
    d.rounded_rectangle([P(x - 300), P(y + dy), P(x + 300), P(y + 260)], P(28), fill=(60, 70, 120, 255), outline=CYAN + (255,), width=I(6))
    d.rectangle([P(x - 330), P(y - 26 + dy), P(x + 330), P(y + dy)], fill=(190, 210, 240, 255))
    d.rounded_rectangle([P(x - 260), P(y + 90 + dy * 0.5), P(x + 260), P(y + 220)], P(18), fill=(8, 12, 24, 255), outline=GOLD + (200,), width=I(4))
    text(d, (x, y + 155 + dy * 0.25), txt, 58, GOLD, stroke=0)

def sugar(d, x, y, s=1.0):
    d.polygon([(P(x - 60 * s), P(y - 40 * s)), (P(x), P(y - 75 * s)), (P(x + 60 * s), P(y - 40 * s)), (P(x), P(y - 5 * s))], fill=(255, 255, 255, 255))
    d.polygon([(P(x - 60 * s), P(y - 40 * s)), (P(x), P(y - 5 * s)), (P(x), P(y + 60 * s)), (P(x - 60 * s), P(y + 25 * s))], fill=(200, 215, 240, 255))
    d.polygon([(P(x + 60 * s), P(y - 40 * s)), (P(x), P(y - 5 * s)), (P(x), P(y + 60 * s)), (P(x + 60 * s), P(y + 25 * s))], fill=(160, 180, 215, 255))

def surface(img, y0, t, heat=0.0):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    R = 2600; cy = y0 + R
    d.ellipse([P(540 - R), P(y0), P(540 + R), P(cy + R)], fill=(40, 90, 170, 255))
    d.ellipse([P(540 - R + 30), P(y0 + 8), P(540 + R - 30), P(cy + R)], fill=(70, 140, 220, 255))
    r = np.random.RandomState(11)
    for k in range(40):
        x = r.rand() * 1080; y = y0 + 40 + r.rand() * 500; rr = 6 + 20 * r.rand()
        d.ellipse([P(x - rr * 2), P(y - rr * 0.5), P(x + rr * 2), P(y + rr * 0.5)], fill=(150, 220, 255, 160))
    for k in range(10):
        rr = R - k * 6
        d.arc([P(540 - rr), P(y0 + k * 6), P(540 + rr), P(cy + rr)], 240, 300, fill=(230, 250, 255, 255 - k * 22), width=I(4))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, 540, y0 + 40, 420, CYAN, int(90 + 120 * heat))

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        void(img, 1)
        field_lines(img, 540, 830, 170, t)
        nstar(img, 540, 830, 170 + 14 * eo(clamp(u / 3)), t)
        astronaut(img, 860 + 20 * math.sin(t * 1.1), 1130 - 15 * math.sin(t * 1.5), 0.36, rot=-20 + 8 * math.sin(t), arms=0.9, legs=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "SUPONGAMOS QUE…", 82, CYAN, stroke=8)
        pill(img, 540, 435, "PARTE 1 · ESTRELLA DE NEUTRONES", 40, t, 0.2, face=GOLD)
        stamp(img, "¡UNA ESTRELLA MUERTA!", 540, 1250, t, en(0) - 0.8, size=74, face=HOT)
    elif i == 1:
        void(img, 2, 1)
        k = eo(clamp((u - 0.3) / 2.6))
        R = 360 * (1 - k) + 70 * k
        if k < 0.98:
            put_sphere(img, 540, 830, R, t * 0.2, "sun", light=(-0.3, -0.3, 0.9), atmo=(255, 170, 60))
        if k > 0.6:
            a = clamp((k - 0.6) / 0.4)
            dd = ImageDraw.Draw(img, "RGBA"); glow(dd, 540, 830, 260 * a, ICE, int(220 * a))
        if k > 0.95:
            nstar(img, 540, 830, 70, t, beam=True, L=700)
        d = ImageDraw.Draw(img, "RGBA")
        km = 1400000 * (1 - k) + 20 * k
        text(d, (540, 330), f"{int(km):,} KM", 92, GOLD, stroke=8)
        pill(img, 540, 1160, "LA MASA DEL SOL", 52, t, st(1) + 0.2, face=CYAN)
        stamp(img, "¡EN SOLO 20 KM!", 540, 1290, t, st(1) + 3.0, size=82, face=HOT)
    elif i == 2:
        void(img, 3)
        d = ImageDraw.Draw(img, "RGBA")
        k = clamp((u - 0.4) / 0.5); crush = eo(clamp((u - 0.9) / 0.4))
        cy = 330 + (715 + 60 * crush - 330) * eo(k)
        glow(d, 540, cy, 110, CYAN, 200)
        sugar(d, 540, cy, 1.0)
        tons = 0 if u < 0.9 else int(1e9 * eo(clamp((u - 0.9) / 1.8)))
        scale_box(d, 540, 800, crush, f"{tons:,} T")
        if crush > 0.5:  # grietas
            r = np.random.RandomState(3)
            for j in range(8):
                a0 = -math.pi + j * math.pi / 7 + r.rand() * 0.2
                d.line([P(540), P(1062), P(540 + math.cos(a0) * 480), P(1062 - math.sin(a0) * 60 + 60)], fill=CYAN + (220,), width=I(6))
        pill(img, 540, 420, "1 TERRÓN DE AZÚCAR", 54, t, st(2) + 0.1, face=ICE)
        pill(img, 540, 1175, "= 3,000 EMPIRE STATE", 50, t, st(2) + 2.4, face=GOLD)
        stamp(img, "¡1,000 MILLONES DE T!", 540, 1290, t, st(2) + 2.9, size=74, face=HOT)
    elif i == 3:
        void(img, 4, 1)
        surface(img, 1130, t)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.4) / 2.2))
        stretched(img, 540, 950 + 150 * k, max(0.08, 1 - 0.92 * k), 1 + 1.6 * k, col=GOLD)
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(7):  # flechas de gravedad
            x = 180 + j * 120; y = 520 + ((u * 600 + j * 90) % 360)
            d.line([P(x), P(y), P(x), P(y + 70)], fill=CYAN + (200,), width=I(8))
            d.polygon([(P(x - 18), P(y + 60)), (P(x + 18), P(y + 60)), (P(x), P(y + 92))], fill=CYAN + (220,))
        counter(d, lambda v: f"×{int(v):,}", 540, 400, t, st(3) + 0.2, 2.2, 84, GOLD, 100000000000)
        stamp(img, "¡APLASTADO!", 540, 1290, t, st(3) + 2.7, size=88, face=HOT)
    elif i == 4:
        void(img, 5)
        surface(img, 1120, t, heat=clamp((u - 1.6) / 0.3))
        d = ImageDraw.Draw(img, "RGBA")
        k = clamp((u - 0.2) / 1.4)
        if k < 1:
            y = 300 + 800 * k ** 2
            for j in range(1, 6): glow(d, 540, y - j * 40 * k, 30 - 4 * j, ICE, 140 - 22 * j)
            d.rounded_rectangle([P(500), P(y - 45), P(580), P(y + 45)], P(30), fill=(255, 240, 245, 255), outline=(255, 200, 215, 255), width=I(4))
        else:
            b = u - 1.6
            if b > 0:
                rad = 120 + 900 * eo(clamp(b / 0.8))
                fade = 1 - clamp((b - 0.6) / 1.6) * 0.6
                glow(d, 540, 1110, rad, GOLD, int(230 * fade))
                glow(d, 540, 1110, rad * 0.5, (255, 255, 240), int(255 * fade))
                for j in range(16):
                    an = -math.pi * j / 15
                    rr = rad * 0.9
                    d.line([P(540), P(1110), P(540 + math.cos(an) * rr), P(1110 + math.sin(an) * rr)], fill=(255, 240, 200, int(160 * fade)), width=I(6))
        pill(img, 540, 420, "1 MALVAVISCO", 56, t, st(4) + 0.1, face=ICE)
        counter(d, lambda v: f"{int(v):,} BOMBAS H", 540, 560, t, st(4) + 1.7, 1.4, 78, GOLD, 1000)
        stamp(img, "¡BOOM!", 540, 1290, t, st(4) + 1.75, size=110, face=HOT)
    elif i == 5:
        void(img, 6, 1)
        sw = st(5) + 3.2
        if t < sw:
            nstar(img, 540, 1250, 120, t, beam=False)
            d = ImageDraw.Draw(img, "RGBA")
            speedlines(d, t, 22, ICE, vertical=True, a=170)
            k = eo(clamp(u / 2.5))
            ry = 980 - 300 * k + 8 * math.sin(t * 40)
            glow(d, 540, ry + 150, 70, GOLD, 230)
            d.polygon([(P(540), P(ry - 130)), (P(590), P(ry - 40)), (P(590), P(ry + 100)), (P(490), P(ry + 100)), (P(490), P(ry - 40))], fill=(235, 240, 250, 255))
            d.polygon([(P(490), P(ry + 40)), (P(440), P(ry + 120)), (P(490), P(ry + 100))], fill=HOT + (255,))
            d.polygon([(P(590), P(ry + 40)), (P(640), P(ry + 120)), (P(590), P(ry + 100))], fill=HOT + (255,))
            d.ellipse([P(520), P(ry - 40), P(560), P(ry)], fill=CYAN + (255,))
            d.polygon([(P(505), P(ry + 100)), (P(575), P(ry + 100)), (P(540), P(ry + 200 + 30 * math.sin(t * 50)))], fill=GOLD + (255,))
            counter(d, lambda v: f"{int(v):,} KM/S", 540, 400, t, st(5) + 0.2, 2.0, 84, GOLD, 150000)
            pill(img, 540, 520, "½ VELOCIDAD DE LA LUZ", 46, t, st(5) + 0.8, face=CYAN)
        else:
            b = t - sw
            field_lines(img, 540, 820, 140, t, 150)
            nstar(img, 540, 820, 140, t, spin=1 + 4 * clamp(b / 1.0), L=1100)
            d = ImageDraw.Draw(img, "RGBA")
            counter(d, lambda v: f"{int(v)} VUELTAS", 540, 380, t, sw + 0.1, 1.4, 92, GOLD, 716)
            pill(img, 540, 500, "CADA SEGUNDO", 52, t, sw + 0.2, face=CYAN)
            stamp(img, "¡716 POR SEGUNDO!", 540, 1290, t, sw + 1.6, size=80, face=HOT)
    elif i == 6:
        void(img, 7)
        nstar(img, 540, 900, 130, t, L=900)
        d = ImageDraw.Draw(img, "RGBA")
        # cronómetro
        cx, cy = 540, 900
        d.ellipse([P(cx - 210), P(cy - 210), P(cx + 210), P(cy + 210)], outline=ICE + (230,), width=I(10))
        d.rectangle([P(cx - 30), P(cy - 260), P(cx + 30), P(cy - 215)], fill=ICE + (255,))
        an = -math.pi / 2 + u * 2.2
        d.line([P(cx), P(cy), P(cx + math.cos(an) * 180), P(cy + math.sin(an) * 180)], fill=GOLD + (255,), width=I(10))
        text(d, (cx, cy + 285), "? SEG", 90, GOLD, stroke=8)
        pill(img, 540, 380, "¿CUÁNTOS SEGUNDOS", 56, t, st(6) + 0.1, face=CYAN)
        pill(img, 540, 490, "DURARÍAS AHÍ? DIME EL NÚMERO", 42, t, st(6) + 0.5, face=GOLD)
        if t > en(6) - 1.5: pill(img, 540, 1290, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.5, face=HOT, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.0, st(2) + 1.3, st(3) + 2.7, st(4) + 1.75, st(5) + 3.2, st(5) + 4.8]
