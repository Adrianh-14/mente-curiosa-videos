# CRISTALES DE NAICA (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
SEL = (246, 236, 210); SEL_D = (196, 176, 140); SEL_L = (255, 252, 240); AMBER = (255, 190, 90)
ROCKC = (58, 36, 30); ROCKC2 = (84, 52, 40); SAND = (222, 170, 100); SAND2 = (190, 130, 70)
_CV = {}

def cave_bg(img, heat=0.0, key="cave"):
    """Fondo de cueva: degradado cálido + paredes rocosas con estalactitas (cacheado)."""
    k = (key, round(heat, 1))
    if k not in _CV:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None, None]; x = np.linspace(-1, 1, Wp)[None, :, None]
        top = np.array([20, 10, 18.0]); mid = np.array([90, 50, 40.0]) * (1 - heat) + np.array([150, 50, 30.0]) * heat
        g = np.exp(-((x * 1.1) ** 2 + ((y - 0.5) * 2.0) ** 2))
        arr = top * (1 - g) + mid * g + np.zeros((Hp, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        r = np.random.RandomState(4)
        # techo con estalactitas
        pts = [(0, 0), (0, 300)]
        for j in range(24):
            xx = j * W / 23; yy = 280 + 40 * r.rand()
            pts.append((xx - 14, yy)); pts.append((xx, yy + 50 + 90 * r.rand())); pts.append((xx + 14, yy))
        pts += [(W, 300), (W, 0)]
        d.polygon([(P(a), P(b)) for a, b in pts], fill=ROCKC + (255,))
        # suelo
        fl = [(0, H), (0, 1260)]
        for j in range(16): fl.append((j * W / 15, 1250 + 40 * r.rand()))
        fl += [(W, 1260), (W, H)]
        d.polygon([(P(a), P(b)) for a, b in fl], fill=ROCKC + (255,))
        d.line([(P(a), P(b)) for a, b in fl[1:-1]], fill=ROCKC2 + (255,), width=I(8))
        # paredes laterales
        for side in (0, 1):
            wp = []
            for j in range(14):
                yy = 250 + j * 85; xx = 60 + 50 * r.rand()
                wp.append((xx if side == 0 else W - xx, yy))
            wp = ([(0, 250)] + wp + [(0, 1350)]) if side == 0 else ([(W, 250)] + wp + [(W, 1350)])
            d.polygon([(P(a), P(b)) for a, b in wp], fill=ROCKC2 + (255,))
        if len(_CV) > 8: _CV.clear()
        _CV[k] = im
    img.paste(_CV[k], (0, 0))

def crystal(img, x, y, L, w, ang, t=0, a=1.0, col=SEL, shine=True):
    """Prisma de selenita: base (x,y), longitud L, ancho w, ángulo en grados (0 = derecha)."""
    an = math.radians(ang); ca, sa = math.cos(an), math.sin(an)
    nx, ny = -sa, ca
    tip = L * 0.9
    def Q(u, v): return (P(x + ca * u + nx * v), P(y + sa * u + ny * v))
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    body = [Q(0, -w / 2), Q(tip, -w / 2), Q(L, 0), Q(tip, w / 2), Q(0, w / 2)]
    d.polygon(body, fill=col + (235,))
    d.polygon([Q(0, -w / 2), Q(tip, -w / 2), Q(L, 0), Q(tip, -w * 0.08), Q(0, -w * 0.08)], fill=_shade(col, 1.06) + (245,))
    d.polygon([Q(0, w * 0.18), Q(tip, w * 0.18), Q(L, 0), Q(tip, w / 2), Q(0, w / 2)], fill=_shade(col, 0.8) + (240,))
    d.line([Q(0, -w * 0.08), Q(tip, -w * 0.08), Q(L, 0)], fill=SEL_L + (255,), width=I(max(2, w * 0.06)))
    d.polygon(body, outline=(120, 96, 70, 255), width=I(3))
    if shine:
        f = (t * 0.35 + (x + y) * 0.001) % 1.6
        if f < 1:
            u0 = tip * f
            d.polygon([Q(u0, -w / 2), Q(u0 + w * 0.5, -w / 2), Q(u0 + w * 0.2, w / 2), Q(u0 - w * 0.3, w / 2)], fill=(255, 255, 255, 120))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)

# cristales del fondo (base_x, base_y, L, w, ángulo)
FIELD = [(80, 1290, 540, 130, -55), (1000, 1290, 540, 130, -125), (300, 1310, 400, 100, -76), (780, 1310, 400, 100, -104),
         (-30, 900, 470, 120, -14), (1110, 860, 470, 120, -166), (-20, 430, 520, 110, 24), (1100, 410, 520, 110, 156),
         (-30, 1130, 400, 90, -36), (1110, 1110, 400, 90, -144)]

def crystal_field(img, t, grow=1.0, a=1.0, glowc=AMBER):
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, 540, 820, 380, glowc, 70, 7)
    for k, (x, y, L, w, ang) in enumerate(FIELD):
        g = clamp(grow * 1.4 - k * 0.04)
        if g > 0.02: crystal(img, x, y, L * eo(g), w, ang, t, a)

def drops(d, x, y, t, n=5, col=CYAN):
    for k in range(n):
        ph = (t * 1.3 + k / n) % 1
        dx = x - 40 + k * 20; dy = y + ph * 120
        d.ellipse([P(dx - 7), P(dy - 7), P(dx + 7), P(dy + 9)], fill=col + (int(255 * (1 - ph)),))
        d.polygon([(P(dx - 6), P(dy - 2)), (P(dx), P(dy - 16)), (P(dx + 6), P(dy - 2))], fill=col + (int(255 * (1 - ph)),))

def steam(img, t, a=1.0):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(9)
    for k in range(26):
        x = r.rand() * W + 40 * math.sin(t * 0.7 + k); ph = (t * 0.12 + r.rand()) % 1
        y = 1300 - ph * 1050; rr = 50 + 70 * ph
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(255, 235, 220, int(50 * a * math.sin(ph * math.pi))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(10))))

def building(d, x, base, h, floors=3):
    w = 190
    d.rectangle([P(x - w / 2), P(base - h), P(x + w / 2), P(base)], fill=(70, 110, 170, 255), outline=(20, 30, 50, 255), width=I(4))
    fh = h / floors
    for f in range(floors):
        for c in range(3):
            wx = x - w / 2 + 25 + c * 55; wy = base - h + f * fh + fh * 0.22
            d.rectangle([P(wx), P(wy), P(wx + 36), P(wy + fh * 0.45)], fill=(255, 230, 140, 255))
    d.rectangle([P(x - w / 2 - 8), P(base - h - 12), P(x + w / 2 + 8), P(base - h)], fill=(40, 60, 100, 255))

def follow_pill(img, t, t0):
    pill(img, 540, 1250, "→ SÍGUEME · PARTE 2 MAÑANA", 40, t, t0, face=CYAN)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        cave_bg(img)
        crystal_field(img, t, grow=clamp(0.25 + t / 2.5))
        d = ImageDraw.Draw(img, "RGBA")
        # explorador bajando por una cuerda
        k = eo(clamp(t / (en(0) - 0.9)))
        fy = 320 + 520 * k
        d.line([P(540), P(240), P(540), P(fy - 60)], fill=(230, 220, 200, 255), width=I(5))
        glow(d, 540, fy - 40, 60, (255, 240, 180), 110, 5)
        figure(img, 540, fy, 0.5, col=(60, 160, 255), arms=0.9, legs=0.2 + 0.2 * math.sin(t * 4))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 220, 470, "PARTE 1", 58, t, 0.3, face=RED, fg=WHITE)
        pill(img, 860, 470, "MÉXICO", 58, t, 0.8, face=GREEN, fg=INK)
        follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡ENTRAS!", 540, 1100, t, en(0) - 0.8, size=86, rot=-6)
    elif i == 1:
        # corte del terreno: desierto arriba, pozo de mina, cueva abajo
        d.rectangle([0, 0, P(W), P(470)], fill=(120, 170, 230, 255))
        sun(d, 860, 340, 60, t)
        bands = [(470, SAND), (560, (200, 140, 80)), (700, (170, 110, 70)), (860, (140, 90, 60)), (1020, (110, 70, 50))]
        for yy, c in bands: d.rectangle([0, P(yy), P(W), P(H)], fill=c + (255,))
        for cx_ in (150, 300): d.rounded_rectangle([P(cx_ - 14), P(380), P(cx_ + 14), P(470)], P(14), fill=(60, 140, 70, 255))
        # pozo
        k = eo(clamp((u - 0.2) / 3.2))
        bottom = 470 + 650 * k
        d.rectangle([P(500), P(470), P(580), P(bottom)], fill=(30, 20, 18, 255))
        d.rectangle([P(470), P(420), P(610), P(470)], fill=(90, 90, 100, 255))
        # cueva al fondo
        ca = clamp((u - 2.6) / 0.6)
        if ca > 0:
            lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
            dl.ellipse([P(200), P(1080), P(880), P(1360)], fill=(40, 20, 24, 255))
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * ca))); img.alpha_composite(lay)
            for (x, y, L, w, an) in [(260, 1320, 300, 34, -30), (820, 1320, 320, 34, -150), (480, 1340, 220, 26, -70), (640, 1340, 240, 26, -110), (300, 1130, 220, 22, 15)]:
                crystal(img, x, y, L * eo(ca), w, an, t)
            d = ImageDraw.Draw(img, "RGBA"); glow(d, 540, 1220, 220, AMBER, int(80 * ca), 5)
        figure(img, 540, min(bottom - 30, 1180), 0.28, col=(255, 200, 40), arms=0.9)
        d = ImageDraw.Draw(img, "RGBA")
        depth_gauge(img, 300 * k, 300, "m", YEL, x=960, y0=480, y1=1300)
        pill(img, 300, 300, "NAICA · CHIHUAHUA", 46, t, st(1) + 0.3, face=YEL)
        if u > 3.0: timechip(img, "AÑO 2000", t, st(1) + 3.0, y=650, col=YEL)
        if u > 4.2: stamp(img, "¡MINEROS!", 300, 820, t, st(1) + 4.2, size=72, rot=-6)
    elif i == 2:
        cave_bg(img)
        d = ImageDraw.Draw(img, "RGBA")
        base = 1240
        # edificio de 3 pisos como escala
        bh = 600
        building(d, 820, base, bh)
        # cristal gigante que crece hacia arriba
        g = eo(clamp((u - 0.3) / 2.4))
        glow(d, 380, base - 340, 260, AMBER, 90, 6)
        crystal(img, 380, base + 20, 760 * g, 150, -90, t)
        figure(img, 560, base - 70, 0.36, col=(60, 160, 255), arms=0.9, legs=0.3)
        d = ImageDraw.Draw(img, "RGBA")
        # regla
        d.line([P(170), P(base), P(170), P(base - 700 * g)], fill=YEL + (255,), width=I(6))
        for m in range(12):
            yy = base - m * 700 / 11
            if yy >= base - 700 * g: d.line([P(150), P(yy), P(190), P(yy)], fill=YEL + (255,), width=I(4))
        counter(d, lambda v: f"{int(round(v))} m", 540, 330, t, st(2) + 0.3, 2.4, 120, YEL, 11)
        if u > 3.0: pill(img, 820, 560, "3 PISOS", 48, t, st(2) + 3.0, face=CYAN)
        if u > 3.8:
            counter(d, lambda v: f"{int(v)} TONELADAS", 540, 460, t, st(2) + 3.8, 1.4, 70, WHITE, 55)
        if u > 5.4: stamp(img, "¡GIGANTES!", 540, 1080, t, st(2) + 5.4, size=84, rot=5)
    elif i == 3:
        cave_bg(img, heat=clamp(u / 2.5))
        crystal_field(img, t, a=0.9, glowc=(255, 120, 40))
        steam(img, t, clamp(u / 1.5))
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([P(110), P(380), P(970), P(1180)], P(40), fill=(10, 8, 12, 170))
        hk = eo(clamp((u - 0.2) / 2.0))
        thermo(d, 250, 720, 0.1 + 0.8 * hk, "", RED)
        counter(d, lambda v: f"{int(v)} °C", 620, 560, t, st(3) + 0.2, 2.0, 130, ORANGE, 58)
        if u > 1.8:
            gauge(img, 640, 900, 150, eo(clamp((u - 1.8) / 1.4)) * 0.99, "HUMEDAD", t)
            d = ImageDraw.Draw(img, "RGBA")
            counter(d, lambda v: f"{int(v)} %", 640, 1080, t, st(3) + 1.8, 1.4, 70, CYAN, 99)
        if u > 3.6: stamp(img, "¡SAUNA MORTAL!", 540, 1260, t, st(3) + 3.6, size=70, rot=-5)
    elif i == 4:
        cave_bg(img, heat=1.0)
        crystal_field(img, t, a=0.85, glowc=(255, 90, 40))
        steam(img, t, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        wob = 6 * math.sin(t * 9) * clamp((u - 2) / 2)
        figure(img, 540 + wob, 880, 0.75, rot=wob, col=(60, 160, 255), arms=0.15, legs=0.2)
        d = ImageDraw.Draw(img, "RGBA")
        drops(d, 470, 650, t, 3); drops(d, 620, 660, t + 0.4, 3)
        glow(d, 540, 760, 160, (255, 60, 40), int(60 + 50 * math.sin(t * 6)), 5)
        rem = max(0, 600 - 600 * clamp((u - 0.5) / 4.0))
        timechip(img, f"{int(rem // 60):02d}:{int(rem % 60):02d}", t, st(4) + 0.3, y=420, col=RED)
        pill(img, 540, 1210, "SIN SUDOR QUE ENFRÍE", 44, t, st(4) + 0.8, face=ORANGE)
        if u > 4.6:
            a = clamp((u - 4.6) / 0.5)
            img.alpha_composite(Image.new("RGBA", img.size, (160, 0, 0, int(70 * a * (0.6 + 0.4 * math.sin(t * 8))))))
            stamp(img, "¡PELIGRO!", 540, 1080, t, st(4) + 4.6, size=90, rot=6)
    elif i == 5:
        cave_bg(img)
        crystal_field(img, t)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.2) / 3.5))
        x = 300 + 300 * k
        glow(d, x, 900, 110, CYAN, 80, 5)
        astronaut(img, x, 900 + 6 * math.sin(t * 4), 0.62, rot=4 * math.sin(t * 3), suitc=(255, 150, 50), t=t, legs=0.3 + 0.3 * math.sin(t * 5))
        d = ImageDraw.Draw(img, "RGBA")
        for j in range(5):  # copos (frío del traje)
            an = t * 1.5 + j * 1.256; sx, sy = x + math.cos(an) * 150, 900 + math.sin(an) * 150
            for m in range(3):
                b = math.radians(m * 60)
                d.line([P(sx - 16 * math.cos(b)), P(sy - 16 * math.sin(b)), P(sx + 16 * math.cos(b)), P(sy + 16 * math.sin(b))], fill=CYAN + (230,), width=I(4))
        pill(img, 540, 330, "CIENTOS DE MILES DE AÑOS", 50, t, st(5) + 0.3, face=YEL)
        if u > 2.4: pill(img, 540, 1240, "TRAJE REFRIGERADO", 52, t, st(5) + 2.4, face=CYAN)
        if u > 4.4: stamp(img, "¡SOLO ASÍ!", 820, 560, t, st(5) + 4.4, size=76, rot=6)
    elif i == 6:
        cave_bg(img)
        crystal_field(img, t)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 400, "¿TÚ ENTRARÍAS?", 64, t, st(6) + 0.2, face=YEL)
        share_plane(img, t, st(6) + 1.4, y=900)
        if t > en(6) - 1.8: pill(img, 540, 1240, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.8, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 4.2, st(2) + 5.4, st(3) + 3.6, st(4) + 4.6, st(5) + 4.4]
