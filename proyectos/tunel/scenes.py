# TÚNEL — "¿Qué pasaría si…?" saltas a un túnel que atraviesa la Tierra (se ejecuta dentro de engine/viral.py)
# Paleta: magma — carbón/granate con brasas naranjas, capas de la Tierra (corteza, manto, núcleo) y acentos turquesa
# (distinta del vacío negro-azulado con nebulosa violeta de neutrones)
EMBER = (255, 140, 40); LAVA = (255, 90, 30); GOLD = (255, 210, 90); CORE = (255, 245, 200)
TEAL = (60, 230, 210); CREAM = (255, 244, 225); CRUST = (110, 74, 50); MANT = (196, 70, 26); OUTC = (250, 150, 40)
SUIT = (60, 230, 210)

_BG = {}
def magma_bg(img, heat=0.0):
    key = round(heat, 2)
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        top = np.array([16, 8, 8.0]); mid = np.array([58, 18, 10.0]); low = np.array([20, 6, 4.0])
        f1 = np.clip(y / 0.5, 0, 1); f2 = np.clip((y - 0.5) / 0.5, 0, 1)
        arr = top * (1 - f1)[..., None] + mid * f1[..., None]
        arr = arr * (1 - f2)[..., None] + low * f2[..., None]
        g = np.exp(-((x * 1.3) ** 2 + ((y - 0.45) * 2.6) ** 2))[..., None]
        arr = arr + g * np.array([90, 34, 8.0]) * (0.6 + heat)
        _BG[key] = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    img.paste(_BG[key], (0, 0))

RE = np.random.RandomState(5)
EMB = [(RE.rand() * W, RE.rand() * H, 2 + 4 * RE.rand(), 40 + 90 * RE.rand(), RE.rand() * 6.28) for _ in range(40)]
def embers(img, t, a=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, sp, ph in EMB:
        yy = 240 + (y - sp * t) % 1150; xx = x + 18 * math.sin(t * 0.8 + ph)
        aa = int(a * (120 + 90 * math.sin(t * 3 + ph)))
        if aa > 10:
            glow(d, xx, yy, r * 2.2, EMBER, aa // 2, 4)
            d.ellipse([P(xx - r), P(yy - r), P(xx + r), P(yy + r)], fill=GOLD + (aa,))

_CUT = {}
def earth_cut(img, cx, cy, R, t, tunnel=True, tw=34):
    """Tierra cortada a la mitad: capas concéntricas + túnel vertical"""
    key = (int(R), tunnel, tw)
    if key not in _CUT:
        Rp = int(P(R)); sz = 2 * Rp + 4
        ys, xs = np.mgrid[0:sz, 0:sz].astype(float)
        dx, dy = (xs - sz / 2) / Rp, (ys - sz / 2) / Rp; r = np.sqrt(dx * dx + dy * dy)
        col = np.zeros((sz, sz, 3))
        def band(r0, r1, c0, c1):
            m = (r >= r0) & (r < r1); f = np.clip((r - r0) / max(1e-6, r1 - r0), 0, 1)[..., None]
            col[m] = (np.array(c0, float) * (1 - f) + np.array(c1, float) * f)[m]
        band(0, 0.19, CORE, (255, 220, 120))
        band(0.19, 0.55, (255, 180, 60), (240, 110, 30))
        band(0.55, 0.92, (220, 80, 24), (150, 40, 16))
        band(0.92, 0.975, CRUST, (90, 60, 40))
        band(0.975, 1.0, (40, 140, 90), (30, 110, 160))
        # textura suave del manto (corrientes)
        noise = np.sin(dx * 13 + np.sin(dy * 7) * 2) * np.cos(dy * 11 + np.sin(dx * 5)) * 18
        mm = (r >= 0.55) & (r < 0.92); col[mm] += noise[mm][:, None]
        a = np.clip((1 - r) * Rp / 1.5, 0, 1) * 255
        if tunnel:
            tm = (np.abs(xs - sz / 2) < P(tw / 2)) & (r < 1.0)
            col[tm] = col[tm] * 0.18 + np.array([10, 6, 6.0]) * 0.82
            ed = (np.abs(np.abs(xs - sz / 2) - P(tw / 2)) < P(2.5)) & (r < 1.0)
            col[ed] = np.array([255, 230, 170.0])
        rgba = np.dstack([np.clip(col, 0, 255), a]).astype("uint8")
        _CUT[key] = Image.fromarray(rgba, "RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, cx, cy, R * 0.5, EMBER, 80 + int(30 * math.sin(t * 3)), 8)
    glow(d, cx, cy, R * 0.12, CORE, 160, 6)
    sp = _CUT[key]
    img.alpha_composite(sp, (int(P(cx) - sp.width / 2), int(P(cy) - sp.height / 2)))

def diver(img, x, y, s, t, rot=180):
    figure(img, x, y, s, rot=rot, col=SUIT, arms=1.0, legs=0.6)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        magma_bg(img)
        embers(img, t, 0.8)
        cx, cy, R = 540, 900, 400
        earth_cut(img, cx, cy, R, t)
        d = ImageDraw.Draw(img, "RGBA")
        # saltador cayendo por el túnel desde el primer fotograma
        k = clamp(t / max(0.5, en(0)))
        fy = cy - R - 40 + (R + 40) * 0.85 * eo(k)
        glow(d, cx, fy, 60, TEAL, 120, 5)
        for j in range(5):
            d.line([P(cx - 10 + j * 5), P(fy - 70 - j * 30), P(cx - 10 + j * 5), P(fy - 40 - j * 30 - 60)], fill=TEAL + (150 - j * 25,), width=I(4))
        diver(img, cx, fy, 0.38, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, CREAM, stroke=8)
        pill(img, 540, 410, "SALTAS AL TÚNEL", 54, t, 0.0, face=TEAL, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡DE LADO A LADO!", 540, 1250, t, en(0) - 0.8, size=76, rot=-5, face=LAVA)
    elif i == 1:
        magma_bg(img, 0.2)
        d = ImageDraw.Draw(img, "RGBA")
        # pozo en primer plano: paredes de roca con estratos que suben rápido
        x0, x1 = 300, 780
        d.rectangle([0, P(240), P(x0), P(1370)], fill=(70, 44, 30, 255)); d.rectangle([P(x1), P(240), P(W), P(1370)], fill=(70, 44, 30, 255))
        d.rectangle([P(x0), P(240), P(x1), P(1370)], fill=(14, 8, 8, 255))
        sp_ = 900 + 1800 * eo(clamp(u / 2.5))
        for k in range(14):
            yy = 240 + (k * 90 - t * sp_) % 1260
            c = (110, 72, 48) if k % 2 else (88, 58, 40)
            d.rectangle([0, P(yy), P(x0), P(yy + 44)], fill=c + (255,)); d.rectangle([P(x1), P(yy), P(W), P(yy + 44)], fill=c + (255,))
        for xb in (x0, x1): d.line([P(xb), P(240), P(xb), P(1370)], fill=GOLD + (220,), width=I(6))
        rs = np.random.RandomState(3)
        for k in range(14):
            lx = x0 + 30 + rs.rand() * (x1 - x0 - 60); ly = 240 + (rs.rand() * 1130 - t * sp_ * 1.3) % 1130
            d.line([P(lx), P(ly), P(lx), P(min(1370, ly + 120 + 120 * rs.rand()))], fill=CREAM + (110,), width=I(5))
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, 540, 820, 110, TEAL, 90, 5)
        diver(img, 540 + 10 * math.sin(t * 9), 820, 0.95, t, rot=180 + 6 * math.sin(t * 5))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} KM/H", 540, 330, t, st(1) + 0.2, 2.6, 96, GOLD, 2100)
        timechip(img, "1 MINUTO", t, st(1) + 0.3, y=450, col=TEAL)
        if u > 2.9: stamp(img, "¡Y NO PARA!", 540, 1240, t, st(1) + 2.9, size=78, rot=4, face=LAVA)
    elif i == 2:
        magma_bg(img, 0.3)
        embers(img, t, 0.5)
        cx, cy, R = 540, 830, 330
        earth_cut(img, cx, cy, R, t)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.2) / 3.0))
        fy = cy - R + R * k
        for j in range(8):
            d.ellipse([P(cx - 10), P(fy - 18 - j * 22 * (0.3 + k)), P(cx + 10), P(fy + 2 - j * 22 * (0.3 + k))], fill=TEAL + (200 - j * 24,))
        glow(d, cx, fy, 34, TEAL, 200, 5)
        d.ellipse([P(cx - 16), P(fy - 16), P(cx + 16), P(fy + 16)], fill=CREAM + (255,))
        counter(d, lambda v: f"{int(v):,} KM/H", 540, 330, t, st(2) + 0.2, 3.0, 100, GOLD, 28000)
        text(d, (540, 430), "AL CRUZAR EL CENTRO", 46, CREAM, stroke=6)
        if u > 3.3: stamp(img, "¡MÁS RÁPIDO QUE UNA BALA!", 540, 1250, t, st(2) + 3.3, size=62, rot=-4, face=LAVA)
    elif i == 3:
        magma_bg(img, 0.7)
        embers(img, t, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 470, 860
        glow(d, cx, cy, 300, LAVA, 140, 8)
        glow(d, cx, cy, 230, GOLD, 180, 7)
        d.ellipse([P(cx - 210), P(cy - 210), P(cx + 210), P(cy + 210)], fill=(255, 226, 150, 255))
        for k in range(9):
            an = k * 0.7 + t * 0.6; rr = 60 + 22 * k
            d.arc([P(cx - rr), P(cy - rr * 0.8), P(cx + rr), P(cy + rr * 0.8)], math.degrees(an), math.degrees(an) + 70, fill=(255, 250, 225, 200), width=I(8))
        glow(d, cx, cy, 90, CORE, 200, 6)
        text(d, (cx, cy), "HIERRO", 54, (120, 50, 10), stroke=0)
        counter(d, lambda v: f"{int(v):,} °C", 540, 340, t, st(3) + 0.2, 2.2, 116, GOLD, 5200)
        text(d, (540, 450), "EN EL NÚCLEO", 48, CREAM, stroke=6)
        if u > 2.0:
            a2 = eo(clamp((u - 2.0) / 0.5))
            sun(d, 850, 640, 90 * a2, t)
            if a2 > 0.6: text(d, (850, 800), "SOL ≈ 5,500 °C", 40, CREAM, stroke=5)
        if u > 2.9: stamp(img, "¡CASI COMO EL SOL!", 540, 1250, t, st(3) + 2.9, size=72, rot=4, face=LAVA)
    elif i == 4:
        magma_bg(img, 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 540, 840
        # cámara esférica en el centro de la Tierra
        glow(d, cx, cy, 380, OUTC, 90, 8)
        d.ellipse([P(cx - 330), P(cy - 330), P(cx + 330), P(cy + 330)], fill=(255, 200, 110, 255))
        d.ellipse([P(cx - 250), P(cy - 250), P(cx + 250), P(cy + 250)], fill=(40, 14, 8, 255))
        # flechas de presión hacia dentro
        pul = 0.5 + 0.5 * math.sin(t * 6)
        for k in range(12):
            an = k / 12 * 6.283 + 0.26
            r0, r1 = 380 - 20 * pul, 270 - 10 * pul
            x0, y0 = cx + math.cos(an) * r0, cy + math.sin(an) * r0; x1, y1 = cx + math.cos(an) * r1, cy + math.sin(an) * r1
            d.line([P(x0), P(y0), P(x1), P(y1)], fill=LAVA + (255,), width=I(16))
            px, py = -math.sin(an), math.cos(an)
            d.polygon([(P(x1 - math.cos(an) * 10), P(y1 - math.sin(an) * 10)), (P(x1 + math.cos(an) * 26 + px * 24), P(y1 + math.sin(an) * 26 + py * 24)), (P(x1 + math.cos(an) * 26 - px * 24), P(y1 + math.sin(an) * 26 - py * 24))], fill=LAVA + (255,))
        counter(d, lambda v: f"{v / 1e6:.1f} MILLONES", 540, 320, t, st(4) + 0.2, 2.0, 92, GOLD, 3.6e6)
        text(d, (540, 425), "DE ATMÓSFERAS", 48, CREAM, stroke=6)
        fl = u > 2.4
        d = ImageDraw.Draw(img, "RGBA")
        if fl: glow(d, cx, cy, 90, TEAL, 120, 5)
        diver(img, cx, cy + (12 * math.sin(t * 2) if fl else 0), 0.6, t, rot=(t - st(4) - 2.4) * 40 if fl else 0)
        if fl: pill(img, 540, 1250, "TU PESO: 0 KG", 70, t, st(4) + 2.4, face=TEAL, fg=INK)
    elif i == 5:
        magma_bg(img, 0.1)
        embers(img, t, 0.5)
        cx, cy, R = 540, 840, 340
        earth_cut(img, cx, cy, R, t)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.2) / 3.0))
        fy = cy + R * k + 30 * k
        glow(d, cx, fy, 50, TEAL, 140, 5)
        diver(img, cx, fy, 0.34, t, rot=0)
        d = ImageDraw.Draw(img, "RGBA")
        timechip(img, "38 MINUTOS", t, st(5) + 0.1, y=330, col=GOLD)
        # etiquetas de entrada y salida
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        dl.rounded_rectangle([P(cx + 40), P(cy - R - 50), P(cx + 400), P(cy - R + 20)], P(20), fill=(20, 10, 8, 230), outline=TEAL + (255,), width=I(4))
        text(dl, (cx + 220, cy - R - 15), "REP. DOMINICANA", 38, TEAL, stroke=0)
        place(img, lay, 540, 800, back((u - 0.4) / 0.4))
        if u > 2.6:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.rounded_rectangle([P(cx - 430), P(cy + R - 40), P(cx - 40), P(cy + R + 30)], P(20), fill=(20, 10, 8, 230), outline=GOLD + (255,), width=I(4))
            text(dl, (cx - 235, cy + R - 5), "OCÉANO ÍNDICO", 38, GOLD, stroke=0)
            place(img, lay, 540, 1200, back((u - 2.6) / 0.4))
        if u > 3.4: stamp(img, "¡JUNTO A AUSTRALIA!", 540, 1295, t, st(5) + 3.4, size=66, rot=-4, face=LAVA)
    elif i == 6:
        magma_bg(img, 0.0)
        embers(img, t, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿EN QUÉ PAÍS", 92, CREAM, stroke=9)
        text(d, (540, 430), "TE GUSTARÍA SALIR?", 76, GOLD, stroke=8)
        put_sphere(img, 540, 840, 280, t * 0.35, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        RP = np.random.RandomState(9)
        for k in range(6):
            an = RP.rand() * 6.28; rr = 60 + RP.rand() * 180
            px, py = 540 + math.cos(an) * rr, 840 + math.sin(an) * rr
            ph = clamp((u - 0.3 - k * 0.25) / 0.3)
            if ph > 0:
                glow(d, px, py, 26 * ph, GOLD, 200, 4)
                d.ellipse([P(px - 10), P(py - 10), P(px + 10), P(py + 10)], fill=CREAM + (255,))
        if t < en(6) - 1.5: pill(img, 540, 1250, "DIME CUÁL", 66, t, st(6) + 0.6, face=TEAL, fg=INK)
        else: pill(img, 540, 1250, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=LAVA, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.9, st(2) + 3.3, st(3) + 2.9, st(4) + 2.4, st(5) + 3.4]
