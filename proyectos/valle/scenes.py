# VALLE DE LA MUERTE (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Look: desierto blanqueado por el sol — cielo crema/ámbar, montañas violeta-óxido,
# salar blanco con grietas hexagonales, acentos rojo-calor y magenta; la escena 5 pasa a
# invierno azul-cian. Distinto del turquesa del pulpo y del corte geológico de Kola.
SAND = (238, 200, 140); SALT = (246, 238, 222); HOT = (255, 84, 40); MAGE = (255, 60, 140)
AMBER = (255, 176, 60); VIO = (120, 70, 120); RUST = (170, 84, 60); ICE = (160, 230, 255)
_BG = {}

def _grad(stops, f):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if f <= b:
            g = (f - a) / max(1e-6, b - a)
            return tuple(int(ca[k] * (1 - g) + cb[k] * g) for k in range(3))
    return stops[-1][1]

def desert_bg(img, t, hz=820, winter=0.0, heat=1.0):
    """cielo + montañas + salar. Cacheado por (hz, winter) sin la animación."""
    key = (int(hz), round(winter, 2))
    if key not in _BG:
        if len(_BG) > 40: _BG.clear()
        lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255)); d = ImageDraw.Draw(lay)
        if winter < 0.5:
            sk = [(0, (255, 120, 60)), (0.45, (255, 186, 100)), (1.0, (255, 236, 190))]
            m1, m2 = (150, 80, 110), (110, 56, 90)
            gr = [(0, SALT), (0.5, (232, 208, 170)), (1, (150, 96, 60))]
        else:
            sk = [(0, (20, 30, 80)), (0.6, (60, 90, 150)), (1.0, (150, 180, 220))]
            m1, m2 = (70, 70, 120), (44, 44, 90)
            gr = [(0, (210, 220, 235)), (0.6, (150, 160, 190)), (1, (60, 66, 100))]
        steps = 60
        for k in range(steps):
            f = k / (steps - 1); y0 = hz * k / steps; y1 = hz * (k + 1) / steps + 1
            d.rectangle([0, P(y0), P(W), P(y1)], fill=_grad(sk, f) + (255,))
        # montañas (2 capas)
        r = np.random.RandomState(4)
        for layer_i, (col, amp, base) in enumerate(((m1, 230, hz), (m2, 140, hz + 4))):
            pts = [(0, P(hz + 4))]
            for x in range(0, W + 60, 60):
                yy = base - amp * (0.45 + 0.55 * abs(math.sin(x / (170 + 60 * layer_i) + layer_i * 1.3))) * (0.7 + 0.3 * r.rand())
                pts.append((P(x), P(yy)))
            pts.append((P(W), P(hz + 4)))
            d.polygon(pts, fill=col + (255,))
        # suelo / salar
        for k in range(steps):
            f = k / (steps - 1); y0 = hz + (H - hz) * k / steps; y1 = hz + (H - hz) * (k + 1) / steps + 1
            d.rectangle([0, P(y0), P(W), P(y1)], fill=_grad(gr, f) + (255,))
        # grietas hexagonales en perspectiva
        lc = (170, 140, 110, 200) if winter < 0.5 else (120, 130, 170, 200)
        rows = 14
        for j in range(rows):
            f0 = (j / rows) ** 1.7; f1 = ((j + 1) / rows) ** 1.7
            y0 = hz + 10 + (1500 - hz) * f0; y1 = hz + 10 + (1500 - hz) * f1
            cw = 50 + 260 * f1
            off = (j % 2) * cw / 2
            x = -cw + off
            while x < W + cw:
                xm = 540 + (x - 540) * (0.4 + 0.6 * f1)
                xn = 540 + (x + cw - 540) * (0.4 + 0.6 * f1)
                d.line([(P(xm), P(y0)), (P(xm + (xn - xm) * 0.25), P((y0 + y1) / 2)), (P(xm), P(y1))], fill=lc, width=I(2 + 3 * f1))
                d.line([(P(xm + (xn - xm) * 0.25), P((y0 + y1) / 2)), (P(xn - (xn - xm) * 0.25), P((y0 + y1) / 2))], fill=lc, width=I(2 + 3 * f1))
                x += cw
        # banda inferior oscura para subtítulos
        for k in range(30):
            f = k / 29
            d.rectangle([0, P(1340 + 20 * k), P(W), P(1360 + 20 * k)], fill=(20, 10, 14, int(40 + 200 * f)))
        _BG[key] = lay
    img.alpha_composite(_BG[key])
    if heat > 0 and winter < 0.5:
        lay = layer(); dl = ImageDraw.Draw(lay)
        for k in range(6):
            yy = hz - 30 + k * 26
            pts = [(P(x), P(yy + 7 * math.sin(x / 50 + t * 6 + k))) for x in range(-20, W + 40, 30)]
            dl.line(pts, fill=(255, 240, 210, int(70 * heat)), width=I(10))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(6))))

def hot_sun(img, x, y, r, t, k=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, x, y, r * 2.6, (255, 150, 60), int(90 * k), 8)
    glow(d, x, y, r * 1.5, (255, 230, 150), int(200 * k), 7)
    for n in range(16):
        an = n / 16 * 6.283 + t * 0.3
        L1 = r * (1.25 + 0.1 * math.sin(t * 5 + n))
        d.line([P(x + math.cos(an) * L1), P(y + math.sin(an) * L1), P(x + math.cos(an) * r * 1.7), P(y + math.sin(an) * r * 1.7)], fill=(255, 240, 170, int(230 * k)), width=I(9))
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 250, 220, 255))

def hiker(img, x, y, s, t, walk=True, wipe=False):
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(x - 70 * s), P(y + 135 * s), P(x + 90 * s), P(y + 165 * s)], fill=(60, 30, 20, 90))
    lg = 0.4 + 0.4 * math.sin(t * 7) if walk else 0.3
    figure(img, x, y, s, col=(255, 70, 60), arms=0.9 if wipe else 0.3, legs=lg, wave=wipe, t=t)
    d = ImageDraw.Draw(img, "RGBA")
    # sombrero de ala ancha
    d.ellipse([P(x - 78 * s), P(y - 168 * s), P(x + 78 * s), P(y - 142 * s)], fill=(240, 210, 150, 255), outline=(120, 80, 40, 255), width=I(3))
    d.rounded_rectangle([P(x - 40 * s), P(y - 200 * s), P(x + 40 * s), P(y - 152 * s)], P(14 * s), fill=(240, 210, 150, 255), outline=(120, 80, 40, 255), width=I(3))
    # gotas de sudor
    for n in range(3):
        ph = (t * 1.3 + n / 3) % 1
        gx = x + (-55 + 110 * (n % 2)) * s; gy = y - 120 * s + ph * 60 * s
        d.ellipse([P(gx - 8 * s), P(gy - 12 * s), P(gx + 8 * s), P(gy + 8 * s)], fill=(140, 220, 255, int(255 * (1 - ph))))

def ftext(img, xy, s, size, col=WHITE, a=255, stroke=6):
    if a <= 3: return
    lay = layer(); text(ImageDraw.Draw(lay), xy, s, size, col, 255, stroke=stroke)
    if a < 255: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a / 255)))
    img.alpha_composite(lay)

def big_thermo(img, x, y, frac, col, t):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([P(x - 52), P(y - 420), P(x + 52), P(y + 120)], P(52), fill=(250, 246, 240, 255), outline=(40, 20, 20, 255), width=I(6))
    d.ellipse([P(x - 92), P(y + 60), P(x + 92), P(y + 244)], fill=col + (255,), outline=(40, 20, 20, 255), width=I(6))
    h = 500 * clamp(frac)
    d.rounded_rectangle([P(x - 28), P(y + 110 - h), P(x + 28), P(y + 120)], P(28), fill=col + (255,))
    glow(d, x, y + 110 - h, 60, col, int(120 + 60 * math.sin(t * 8)), 5)
    for k in range(11):
        yy = y - 380 + k * 46
        d.line([P(x + 52), P(yy), P(x + (90 if k % 2 == 0 else 72)), P(yy)], fill=(255, 255, 255, 230), width=I(5))

def rock(d, x, y, s, col=(110, 90, 80)):
    d.polygon([(P(x - 60 * s), P(y + 20 * s)), (P(x - 50 * s), P(y - 30 * s)), (P(x - 10 * s), P(y - 52 * s)), (P(x + 45 * s), P(y - 36 * s)), (P(x + 64 * s), P(y + 8 * s)), (P(x + 40 * s), P(y + 30 * s)), (P(x - 30 * s), P(y + 34 * s))], fill=col + (255,), outline=(40, 30, 30, 255))
    d.polygon([(P(x - 40 * s), P(y - 24 * s)), (P(x - 8 * s), P(y - 44 * s)), (P(x + 30 * s), P(y - 30 * s)), (P(x - 10 * s), P(y - 18 * s))], fill=tuple(min(255, int(c * 1.3)) for c in col) + (255,))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        k = eo(clamp(t / 2.5))
        desert_bg(img, t, hz=820)
        hot_sun(img, 790, 520 - 40 * k, 120 + 30 * k, t, 0.8 + 0.2 * k)
        d = ImageDraw.Draw(img, "RGBA")
        # carretera hacia el horizonte
        d.polygon([(P(500), P(822)), (P(580), P(822)), (P(900), P(1360)), (P(180), P(1360))], fill=(70, 60, 66, 255))
        for n in range(6):
            f0 = ((n / 6 + t * 0.35) % 1); f1 = f0 + 0.06
            y0 = 822 + 540 * f0 ** 1.6; y1 = 822 + 540 * f1 ** 1.6
            d.polygon([(P(540 - 3 - 10 * f0), P(y0)), (P(540 + 3 + 10 * f0), P(y0)), (P(540 + 3 + 10 * f1), P(y1)), (P(540 - 3 - 10 * f1), P(y1))], fill=(255, 220, 80, 255))
        hiker(img, 330, 1080, 0.95, t)
        big_thermo(img, 900, 1000, 0.35 + 0.6 * k, HOT, t)
        text(d, (540, 300), "SUPONGAMOS QUE…", 80, YEL, stroke=8)
        if t > 0.6: pill(img, 380, 440, "VALLE DE LA MUERTE", 48, t, 0.6, face=AMBER)
        stamp(img, "EL LUGAR MÁS CALIENTE", 540, 1240, t, en(0) - 0.9, size=56, face=HOT, rot=-4)
    elif i == 1:
        desert_bg(img, t, hz=560)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp(u / 1.6))
        # nivel del mar: mar a la izquierda, línea punteada
        sea = 700
        d.polygon([(0, P(sea)), (P(260), P(sea)), (P(160), P(1000)), (0, P(1000))], fill=(40, 140, 220, 255))
        for n in range(6):
            xx = 20 + n * 40 + 10 * math.sin(t * 3 + n)
            d.arc([P(xx), P(sea - 12), P(xx + 40), P(sea + 12)], 180, 360, fill=(220, 245, 255, 255), width=I(4))
        for x in range(0, W, 50):
            d.line([P(x), P(sea), P(x + 28), P(sea)], fill=(255, 255, 255, 240), width=I(6))
        text(d, (720, sea - 48), "NIVEL DEL MAR · 0 m", 42, WHITE, stroke=6)
        # cuenca bajo el nivel del mar
        deep = sea + 360 * k
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.polygon([(P(300), P(sea + 4)), (P(440), P(deep)), (P(880), P(deep)), (P(1040), P(sea + 4))], fill=(255, 120, 60, 60))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([P(440), P(deep), P(880), P(deep)], fill=SALT + (255,), width=I(14))
        # flecha de profundidad
        if k > 0.1:
            d.line([P(960), P(sea + 10), P(960), P(deep - 10)], fill=MAGE + (255,), width=I(8))
            d.polygon([(P(940), P(deep - 30)), (P(980), P(deep - 30)), (P(960), P(deep - 2))], fill=MAGE + (255,))
        hiker(img, 650, deep - 150, 0.85, t, walk=False)
        counter(d, lambda v: f"-{int(v)} m", 300, 1250, t, st(1) + 0.2, 1.4, 110, MAGE, 86)
        # cartel
        if u > 1.4:
            a = back(clamp((u - 1.4) / 0.4))
            pill(img, 780, 1250, "BAJO EL MAR", 46, t, st(1) + 1.4, face=SALT)
    elif i == 2:
        desert_bg(img, t, hz=1060, heat=0.6)
        hot_sun(img, 900, 360, 80, t, 0.7)
        d = ImageDraw.Draw(img, "RGBA")
        cols, rows = 14, 11; cw, ch = 62, 50; x0 = 540 - cols * cw / 2; y0 = 470
        lay = layer(); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([P(x0 - 24), P(y0 - 24), P(x0 + cols * cw + 24), P(y0 + rows * ch + 24)], P(26), fill=(30, 14, 20, 225), outline=AMBER + (255,), width=I(5))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        n_on = int(154 * eo(clamp((u - 0.3) / 3.2)))
        for n in range(154):
            cx = x0 + (n % cols) * cw + cw / 2; cy = y0 + (n // cols) * ch + ch / 2
            on = n < n_on
            c = _grad([(0, AMBER), (1, HOT)], n / 153) if on else (90, 60, 70)
            d.rounded_rectangle([P(cx - 24), P(cy - 18), P(cx + 24), P(cy + 18)], P(8), fill=c + (255,))
        counter(d, lambda v: f"{int(v)} DÍAS", 540, 1110, t, st(2) + 0.3, 3.2, 110, YEL, 154)
        if u > 0.5: pill(img, 260, 390, "+38 °C", 56, t, st(2) + 0.5, face=HOT, fg=WHITE)
        if u > 3.6: stamp(img, "¡SIN DESCANSO!", 680, 390, t, st(2) + 3.6, size=56, face=MAGE, rot=5)
    elif i == 3:
        desert_bg(img, t, hz=900)
        lay = layer(); ImageDraw.Draw(lay).rectangle([0, 0, P(W), P(1340)], fill=(255, 60, 20, int(70 * clamp(u / 2))))
        img.alpha_composite(lay)
        hot_sun(img, 760, 520, 150, t, 1.0)
        k = eo(clamp((u - 0.1) / 2.2))
        big_thermo(img, 250, 880, 0.2 + 0.78 * k, HOT, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{v:.1f} °C", 700, 1010, t, st(3) + 0.1, 2.2, 120, YEL, 56.7)
        if u > 2.0:
            # medalla de récord
            a = back(clamp((u - 2.0) / 0.4)); R = 90 * a
            d.polygon([(P(640), P(1120)), (P(700), P(1120)), (P(720), P(1190)), (P(660), P(1170))], fill=(220, 40, 60, 255))
            d.polygon([(P(780), P(1120)), (P(720), P(1120)), (P(700), P(1190)), (P(760), P(1170))], fill=(40, 90, 220, 255))
        if u > 2.2: stamp(img, "RÉCORD MUNDIAL", 700, 1200, t, st(3) + 2.2, size=58, face=MAGE, rot=-5)
    elif i == 4:
        # suelo de cerca: grietas incandescentes y una olla
        desert_bg(img, t, hz=520, heat=0.8)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp(u / 1.8))
        lay = layer(); dl = ImageDraw.Draw(lay)
        r = np.random.RandomState(9)
        for n in range(26):
            x = r.rand() * W; y = 640 + r.rand() * 680; L2 = 80 + 160 * r.rand(); an = r.rand() * 3.14
            dl.line([P(x), P(y), P(x + math.cos(an) * L2), P(y + math.sin(an) * L2 * 0.4)], fill=(255, 90, 30, int(220 * k)), width=I(8))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(4))))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        # olla con agua
        px, py = 700, 1000
        d.ellipse([P(px - 190), P(py + 90), P(px + 190), P(py + 150)], fill=(40, 20, 20, 140))
        d.rounded_rectangle([P(px - 170), P(py - 60), P(px + 170), P(py + 120)], P(30), fill=(150, 160, 175, 255), outline=(40, 40, 50, 255), width=I(6))
        d.ellipse([P(px - 170), P(py - 95), P(px + 170), P(py - 25)], fill=(90, 190, 240, 255), outline=(40, 40, 50, 255), width=I(6))
        for sx in (-1, 1): d.rounded_rectangle([P(px + sx * 170 - (40 if sx > 0 else 0)), P(py - 30), P(px + sx * 170 + (0 if sx > 0 else 40)), P(py - 6)], P(10), fill=(60, 60, 70, 255))
        for n in range(10):
            ph = (t * 1.6 + n * 0.13) % 1
            bx = px - 130 + (n * 29) % 260; by = py - 60 - 10 * math.sin(n)
            rr = 6 + 10 * ph * k
            d.ellipse([P(bx - rr), P(by - rr), P(bx + rr), P(by + rr)], outline=(255, 255, 255, int(230 * k)), width=I(3))
        for n in range(4):
            ph = (t * 0.7 + n / 4) % 1
            sx = px - 90 + n * 60 + 20 * math.sin(t * 2 + n); sy = py - 110 - ph * 260
            glow(d, sx, sy, 40, (255, 255, 255), int(110 * (1 - ph) * k), 4)
        big_thermo(img, 200, 880, 0.3 + 0.62 * k, HOT, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v)} °C", 640, 700, t, st(4) + 0.1, 1.8, 120, YEL, 94)
        if u > 1.9: stamp(img, "¡CASI HIERVE!", 640, 1260, t, st(4) + 1.9, size=62, face=HOT, rot=-5)
    elif i == 5:
        # invierno en la playa del Racetrack: hielo empuja piedras
        desert_bg(img, t, hz=700, winter=1.0)
        d = ImageDraw.Draw(img, "RGBA")
        r = np.random.RandomState(5)
        for n in range(70):
            x = r.rand() * W; y = 250 + r.rand() * 420
            d.ellipse([P(x - 2), P(y - 2), P(x + 2), P(y + 2)], fill=(255, 255, 255, int(120 + 120 * abs(math.sin(t * 2 + n)))))
        k = clamp(u / (en(5) - st(5)))
        lay = layer(); dl = ImageDraw.Draw(lay)
        # placas de hielo
        for n in range(5):
            bx = 80 + n * 230 + 120 * k; by = 900 + (n % 2) * 160
            dl.polygon([(P(bx - 110), P(by - 40)), (P(bx + 90), P(by - 60)), (P(bx + 130), P(by + 30)), (P(bx - 60), P(by + 60))], fill=ICE + (120,), outline=(255, 255, 255, 220), width=I(4))
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        # piedra principal con rastro
        rx0 = 220; rx = rx0 + 460 * eo(k); ry = 1150
        pts = [(P(rx0 + (rx - rx0) * f), P(ry + 34 + 18 * math.sin(f * 4))) for f in np.linspace(0, 1, 30)]
        if len(pts) > 1: d.line(pts, fill=(80, 90, 130, 255), width=I(16))
        rock(d, rx, ry, 2.1)
        for n in range(3):
            rock(d, 160 + n * 330 + 180 * eo(k), 860 + (n % 2) * 120, 0.6, col=(100, 96, 110))
        speedlines(d, t, n=8, col=ICE, dirx=1, a=120)
        ftext(img, (rx, ry - 150), "320 kg", 76, YEL, stroke=7)
        if u > 0.2: pill(img, 300, 420, "INVIERNO", 54, t, st(5) + 0.2, face=ICE)
        if u > 2.4: stamp(img, "¡SE MUEVEN!", 720, 560, t, st(5) + 2.4, size=64, face=MAGE, rot=5)
    elif i == 6:
        desert_bg(img, t, hz=1000, heat=0.7)
        hot_sun(img, 540, 1090, 120, t, 0.9)
        desert_bg_m = None
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 400, "¿CUÁNTAS HORAS", 72, t, st(6) + 0.1, face=YEL)
        pill(img, 540, 525, "AGUANTARÍAS?", 72, t, st(6) + 0.25, face=YEL)
        for k, (lbl, col) in enumerate((("1", ICE), ("3", AMBER), ("6+", HOT))):
            a = clamp((u - 0.8 - k * 0.25) / 0.3)
            if a > 0:
                x = 270 + k * 270
                lay = layer(); dl = ImageDraw.Draw(lay)
                dl.ellipse([P(x - 85), P(660), P(x + 85), P(830)], fill=(24, 10, 18, 235), outline=col + (255,), width=I(8))
                text(dl, (x, 745), lbl, 76, col, stroke=6)
                place(img, lay, x, 745, back(a))
        ftext(img, (540, 900), "DIME EL NÚMERO", 54, WHITE, a=255 * clamp((u - 1.6) / 0.3), stroke=7)
        hiker(img, 860, 1180, 0.6, t, walk=False, wipe=True)
        if t > en(6) - 1.5: pill(img, 480, 1230, "SÍGUEME · PARTE 2", 62, t, en(6) - 1.5, face=MAGE, fg=WHITE)

IMPACT_LIST = [en(0) - 0.9, st(2) + 3.6, st(3) + 2.2, st(4) + 1.9, st(5) + 2.4]
