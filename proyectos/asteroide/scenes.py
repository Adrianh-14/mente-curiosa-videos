# ASTEROIDE DE LOS DINOSAURIOS (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
# Look: Cretácico al atardecer — cielo verde-azulado profundo que se incendia a naranja,
# selva de helechos esmeralda en silueta, dinosaurios negros recortados, asteroide blanco
# incandescente con estela naranja-magenta. Distinto del ciruela "bio" de desenrollar
# y del desierto crema de valle.
TEAL = (30, 170, 160); FIRE = (255, 120, 30); HOTW = (255, 244, 200); MAG = (255, 60, 120)
LIME = (170, 255, 90); JUNG = (10, 46, 40); ROCKC = (96, 80, 74)
_BG = {}

def _grad(stops, f):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if f <= b:
            g = (f - a) / max(1e-6, b - a)
            return tuple(int(ca[k] * (1 - g) + cb[k] * g) for k in range(3))
    return stops[-1][1]

def jungle_bg(img, t, hz=1050, burn=0.0):
    """cielo + volcán + selva. burn 0..1 = el cielo se incendia."""
    key = (int(hz), round(burn, 1))
    if key not in _BG:
        if len(_BG) > 30: _BG.clear()
        lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255)); d = ImageDraw.Draw(lay)
        sk0 = [(0, (6, 24, 40)), (0.55, (24, 96, 104)), (0.85, (250, 150, 80)), (1.0, (255, 210, 140))]
        sk1 = [(0, (40, 6, 10)), (0.5, (150, 30, 20)), (0.85, (255, 110, 30)), (1.0, (255, 220, 120))]
        steps = 70
        for k in range(steps):
            f = k / (steps - 1); y0 = hz * k / steps; y1 = hz * (k + 1) / steps + 1
            c0 = _grad(sk0, f); c1 = _grad(sk1, f)
            c = tuple(int(c0[j] * (1 - burn) + c1[j] * burn) for j in range(3))
            d.rectangle([0, P(y0), P(W), P(y1)], fill=c + (255,))
        # volcán lejano
        vc = (40, 60, 70) if burn < 0.5 else (70, 24, 20)
        d.polygon([(P(620), P(hz)), (P(800), P(hz - 230)), (P(860), P(hz - 230)), (P(1080), P(hz - 40)), (P(1080), P(hz))], fill=vc + (255,))
        # colinas
        r = np.random.RandomState(8)
        for li, (amp, col) in enumerate(((120, (16, 70, 62)), (70, (10, 52, 46)))):
            pts = [(0, P(hz + 10))]
            for x in range(0, W + 40, 40):
                pts.append((P(x), P(hz - amp * (0.4 + 0.6 * abs(math.sin(x / (210 - 50 * li) + li * 2.1))) + li * 30)))
            pts.append((P(W), P(hz + 10)))
            d.polygon(pts, fill=col + (255,))
        # suelo selva
        for k in range(40):
            f = k / 39; y0 = hz + (H - hz) * k / 40; y1 = hz + (H - hz) * (k + 1) / 40 + 1
            d.rectangle([0, P(y0), P(W), P(y1)], fill=_grad([(0, (12, 60, 50)), (1, (4, 18, 16))], f) + (255,))
        # helechos y palmeras en silueta
        for n in range(9):
            px = 40 + n * 125 + r.rand() * 40; base = hz + 40 + r.rand() * 70; h = 160 + r.rand() * 140
            d.line([P(px), P(base), P(px + 14), P(base - h)], fill=(4, 22, 20, 255), width=I(10))
            for a in range(7):
                an = -2.9 + a * 0.48
                ex, ey = px + 14 + math.cos(an) * 110, base - h + math.sin(an) * 60 + 40
                d.line([P(px + 14), P(base - h), P((px + 14 + ex) / 2), P(base - h - 20), P(ex), P(ey)], fill=(4, 22, 20, 255), width=I(12), joint="curve")
        for k in range(30):
            f = k / 29
            d.rectangle([0, P(1340 + 20 * k), P(W), P(1360 + 20 * k)], fill=(4, 6, 8, int(40 + 200 * f)))
        _BG[key] = lay
    img.alpha_composite(_BG[key])

def sauropod(d, x, y, s, col=(6, 18, 18), neck=0.0):
    c = col + (255,)
    d.ellipse([P(x - 150 * s), P(y - 70 * s), P(x + 150 * s), P(y + 60 * s)], fill=c)
    for lx in (-100, -40, 50, 110):
        d.rounded_rectangle([P(x + (lx - 18) * s), P(y), P(x + (lx + 18) * s), P(y + 130 * s)], P(10 * s), fill=c)
    hx, hy = x + 260 * s, y - 260 * s - 40 * s * neck
    d.line([P(x + 100 * s), P(y - 30 * s), P(x + 200 * s), P(y - 150 * s), P(hx), P(hy)], fill=c, width=I(46 * s), joint="curve")
    d.ellipse([P(hx - 34 * s), P(hy - 24 * s), P(hx + 46 * s), P(hy + 22 * s)], fill=c)
    d.line([P(x - 130 * s), P(y - 10 * s), P(x - 260 * s), P(y + 20 * s), P(x - 360 * s), P(y + 70 * s)], fill=c, width=I(36 * s), joint="curve")
    d.line([P(x - 340 * s), P(y + 60 * s), P(x - 420 * s), P(y + 100 * s)], fill=c, width=I(16 * s))

def trex(d, x, y, s, col=(6, 18, 18), look=0.0):
    c = col + (255,)
    d.polygon([(P(x - 150 * s), P(y - 40 * s)), (P(x + 60 * s), P(y - 110 * s)), (P(x + 110 * s), P(y - 40 * s)), (P(x + 30 * s), P(y + 40 * s)), (P(x - 260 * s), P(y + 10 * s))], fill=c)
    hy = y - 170 * s - 20 * look * s
    d.rounded_rectangle([P(x + 60 * s), P(hy), P(x + 210 * s), P(hy + 80 * s)], P(18 * s), fill=c)
    d.line([P(x + 60 * s), P(y - 90 * s), P(x + 90 * s), P(hy + 50 * s)], fill=c, width=I(50 * s))
    d.ellipse([P(x + 150 * s), P(hy + 14 * s), P(x + 166 * s), P(hy + 30 * s)], fill=(255, 210, 80, 255))
    d.line([P(x + 70 * s), P(y - 30 * s), P(x + 110 * s), P(y), P(x + 120 * s), P(y - 10 * s)], fill=c, width=I(10 * s))
    for lx, ph in ((-40, 0), (10, 1)):
        d.line([P(x + lx * s), P(y), P(x + (lx - 20) * s), P(y + 80 * s), P(x + (lx + 10) * s), P(y + 150 * s)], fill=c, width=I(30 * s), joint="curve")
        d.line([P(x + (lx + 10) * s), P(y + 150 * s), P(x + (lx + 50) * s), P(y + 150 * s)], fill=c, width=I(16 * s))

def asteroid(img, x, y, r, t, dx=-1.0, dy=1.0, trail=3.0, heat=1.0):
    """roca incandescente; (dx,dy) = dirección de viaje; la estela va al lado contrario."""
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; px, py = -dy, dx
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    L_ = r * trail
    for k, (wf, col, a) in enumerate(((1.5, MAG, 70), (1.15, FIRE, 140), (0.75, (255, 200, 90), 200), (0.35, HOTW, 255))):
        tx, ty = x - dx * L_ * (1 - 0.12 * k), y - dy * L_ * (1 - 0.12 * k)
        dl.polygon([(P(x + px * r * wf), P(y + py * r * wf)), (P(tx), P(ty)), (P(x - px * r * wf), P(y - py * r * wf))], fill=col + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(P(10)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, x, y, r * 1.5, (255, 170, 80), int(150 * heat), 7)
    rr = np.random.RandomState(3)
    pts = []
    for k in range(14):
        an = k / 14 * 6.283 + t * 0.4
        q_ = r * (0.86 + 0.18 * rr.rand())
        pts.append((P(x + math.cos(an) * q_), P(y + math.sin(an) * q_)))
    d.polygon(pts, fill=ROCKC + (255,))
    for k in range(5):
        cx = x + (rr.rand() - 0.5) * r; cy = y + (rr.rand() - 0.5) * r; cr = r * (0.1 + 0.12 * rr.rand())
        d.ellipse([P(cx - cr), P(cy - cr), P(cx + cr), P(cy + cr)], fill=(60, 48, 46, 255))
    # borde frontal al rojo
    d.arc([P(x - r * 0.95), P(y - r * 0.95), P(x + r * 0.95), P(y + r * 0.95)], math.degrees(math.atan2(dy, dx)) - 70, math.degrees(math.atan2(dy, dx)) + 70, fill=(255, 200, 120, int(255 * heat)), width=I(max(3, r * 0.16)))
    # chispas
    for k in range(10):
        ph = (t * 1.7 + k / 10) % 1
        sx = x - dx * (r + ph * L_ * 0.8) + px * (rr.rand() - 0.5) * r * 2
        sy = y - dy * (r + ph * L_ * 0.8) + py * (rr.rand() - 0.5) * r * 2
        d.ellipse([P(sx - 5), P(sy - 5), P(sx + 5), P(sy + 5)], fill=(255, 230, 150, int(255 * (1 - ph))))

def ftext(img, xy, s, size, col=WHITE, a=255, stroke=6):
    if a <= 3: return
    lay = layer(); text(ImageDraw.Draw(lay), xy, s, size, col, 255, stroke=stroke)
    if a < 255: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a / 255)))
    img.alpha_composite(lay)

def arrow_dim(d, x0, y0, x1, y1, col, w=8):
    d.line([P(x0), P(y0), P(x1), P(y1)], fill=col + (255,), width=I(w))
    for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x0, y0)):
        an = math.atan2(by - ay, bx - ax)
        for s_ in (0.5, -0.5):
            d.line([P(ax), P(ay), P(ax + 30 * math.cos(an + s_)), P(ay + 30 * math.sin(an + s_))], fill=col + (255,), width=I(w))

def bomb_icon(d, x, y, s, col=(255, 200, 90)):
    """hongo atómico"""
    c = col + (255,); c2 = (255, 120, 40, 255)
    d.polygon([(P(x - 10 * s), P(y - 40 * s)), (P(x + 10 * s), P(y - 40 * s)), (P(x + 18 * s), P(y + 30 * s)), (P(x - 18 * s), P(y + 30 * s))], fill=c2)
    d.ellipse([P(x - 26 * s), P(y - 10 * s), P(x + 26 * s), P(y + 4 * s)], fill=c)
    for ox, oy, r in ((-30, -60, 26), (30, -60, 26), (0, -74, 30), (-14, -50, 22), (14, -50, 22)):
        d.ellipse([P(x + (ox - r) * s), P(y + (oy - r) * s), P(x + (ox + r) * s), P(y + (oy + r) * s)], fill=c)
    d.ellipse([P(x - 50 * s), P(y + 20 * s), P(x + 50 * s), P(y + 44 * s)], fill=c2)

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        k = eo(clamp(t / (en(0) - 0.6)))
        jungle_bg(img, t, hz=1060, burn=round(0.2 + 0.6 * k, 1))
        d = ImageDraw.Draw(img, "RGBA")
        sauropod(d, 300, 1130, 0.85, neck=0.6 * k)
        trex(d, 820, 1170, 0.85, look=k)
        ax, ay = 930 - 420 * k, 380 + 330 * k
        asteroid(img, ax, ay, 70 + 40 * k, t, dx=-0.8, dy=1.0, trail=3.2, heat=1.0)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 300), "SUPONGAMOS QUE…", 80, YEL, stroke=8)
        if t > 0.5: pill(img, 420, 430, "EL DÍA DEL ASTEROIDE", 46, t, 0.5, face=FIRE, fg=WHITE)
        stamp(img, "FIN DE LOS DINOSAURIOS", 540, 1270, t, en(0) - 0.9, size=54, face=MAG, rot=-4)
    elif i == 1:
        sky(img, t, 2, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp(u / (en(1) - st(1))))
        put_sphere(img, 540, 1250, 520, 2.15 + 0.05 * k, kind="earth", atmo=(90, 200, 220))
        d = ImageDraw.Draw(img, "RGBA")
        # marcador México
        mx, my = 470, 800
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        glow(d, mx, my, 40, MAG, int(120 + 100 * pulse), 5)
        d.ellipse([P(mx - 16), P(my - 16), P(mx + 16), P(my + 16)], fill=MAG + (255,), outline=WHITE + (255,), width=I(4))
        if u > 1.0: pill(img, mx - 20, my + 90, "MÉXICO", 46, t, st(1) + 1.0, face=MAG, fg=WHITE)
        ax, ay = 900 - 330 * k, 330 + 380 * k
        asteroid(img, ax, ay, 60, t, dx=-0.65, dy=1.0, trail=3.5)
        d = ImageDraw.Draw(img, "RGBA")
        if u > 0.6: ftext(img, (ax + 150, ay - 40), "10 km", 72, YEL, stroke=7)
        pill(img, 540, 300, "HACE 66 MILLONES DE AÑOS", 50, t, st(1) + 0.05, face=TEAL, fg=WHITE)
    elif i == 2:
        sky(img, t, 1, 0.15)
        d = ImageDraw.Draw(img, "RGBA")
        speedlines(d, t, n=22, col=(255, 200, 140), dirx=1, a=170)
        k = eo(clamp(u / (en(2) - st(2))))
        # Tierra -> Luna
        put_sphere(img, 170, 1060, 120, 1.0, kind="earth", atmo=(90, 200, 220))
        put_sphere(img, 920, 1060, 60, 0.4, kind="moon", atmo=(200, 200, 210))
        d = ImageDraw.Draw(img, "RGBA")
        for x in range(310, 840, 34):
            d.ellipse([P(x - 5), P(1055), P(x + 5), P(1065)], fill=(255, 255, 255, 140))
        ax = 300 + 540 * k
        asteroid(img, ax, 1060, 40, t, dx=1.0, dy=0.0, trail=4.0)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} km/h", 540, 560, t, st(2) + 0.1, 1.8, 112, YEL, 72000)
        text(d, (540, 670), "VELOCIDAD DE ENTRADA", 44, WHITE, stroke=6)
        if u > 2.2: timechip(img, "A LA LUNA EN 5 H", t, st(2) + 2.2, y=850, col=FIRE)
        if u > 0.3: pill(img, 920, 1180, "LUNA", 40, t, st(2) + 0.3, face=(220, 220, 230))
    elif i == 3:
        # corte del suelo con el cráter
        k = eo(clamp(u / 1.4))
        d = ImageDraw.Draw(img, "RGBA")
        for yy in range(240, 1360, 20):
            f = (yy - 240) / 1120
            d.rectangle([0, P(yy), P(W), P(yy + 21)], fill=_grad([(0, (60, 14, 10)), (0.3, (170, 50, 20)), (1, (30, 8, 10))], f) + (255,))
        gl = 560
        cols = [(120, 96, 70), (150, 110, 70), (110, 76, 60), (84, 60, 54), (60, 44, 44)]
        for n, c in enumerate(cols):
            d.rectangle([0, P(gl + n * 150), P(W), P(gl + (n + 1) * 150)], fill=c + (255,))
        # agujero
        cw = 430 * k; cd = 560 * k
        if k > 0.02:
            d.ellipse([P(540 - cw), P(gl - cd), P(540 + cw), P(gl + cd)], fill=(30, 8, 6, 255))
            d.rectangle([P(540 - cw - 10), P(gl - cd - 10), P(540 + cw + 10), P(gl)], fill=(0, 0, 0, 0))
            glow(d, 540, gl + cd * 0.6, cw * 0.5, (255, 120, 30), 160, 6)
            d.arc([P(540 - cw), P(gl - cd), P(540 + cw), P(gl + cd)], 0, 180, fill=(255, 160, 60, 255), width=I(10))
        # repintar cielo arriba del suelo (lo borrado)
        for yy in range(240, gl, 20):
            f = (yy - 240) / 1120
            d.rectangle([0, P(yy), P(W), P(min(gl, yy + 21))], fill=_grad([(0, (60, 14, 10)), (0.3, (170, 50, 20)), (1, (30, 8, 10))], f) + (255,))
        # labios del cráter
        for sx in (-1, 1):
            d.polygon([(P(540 + sx * (cw + 10)), P(gl)), (P(540 + sx * (cw + 70)), P(gl - 60 * k)), (P(540 + sx * (cw + 170)), P(gl))], fill=(120, 96, 70, 255))
        # flash y escombros
        fl = clamp(1 - u / 0.8)
        if fl > 0: glow(d, 540, gl, 300, HOTW, int(255 * fl), 8)
        r = np.random.RandomState(2)
        for n in range(30):
            an = -math.pi * (0.1 + 0.8 * r.rand()); sp_ = 300 + 500 * r.rand(); tt = clamp(u / 2.5)
            bx = 540 + math.cos(an) * sp_ * tt; by = gl + math.sin(an) * sp_ * tt + 400 * tt * tt
            rr_ = 6 + 10 * r.rand()
            d.ellipse([P(bx - rr_), P(by - rr_), P(bx + rr_), P(by + rr_)], fill=(255, 150 + int(100 * r.rand()), 60, 255))
        if u > 1.2:
            arrow_dim(d, 540 - cw, gl - 110, 540 + cw, gl - 110, YEL)
            ftext(img, (540, gl - 170), "100 km", 76, YEL, stroke=7)
        if u > 2.0:
            d = ImageDraw.Draw(img, "RGBA")
            arrow_dim(d, 540, gl + 20, 540, gl + cd - 20, CYAN)
            ftext(img, (700, gl + cd * 0.55), "30 km", 76, CYAN, stroke=7)
        if u > 0.25: stamp(img, "¡BOOM!", 830, 330, t, st(3) + 0.25, size=80, face=FIRE, rot=6)
    elif i == 4:
        k = eo(clamp(u / (en(4) - st(4))))
        jungle_bg(img, t, hz=1100, burn=1.0)
        d = ImageDraw.Draw(img, "RGBA")
        # bola de fuego que crece
        R = 180 + 420 * k
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        glow(dl, 540, 1100, R, (255, 90, 20), 230, 8)
        glow(dl, 540, 1100, R * 0.55, (255, 230, 150), 255, 6)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img, "RGBA")
        d.chord([P(540 - R * 0.42), P(1100 - R * 0.42), P(540 + R * 0.42), P(1100 + R * 0.42)], 180, 360, fill=HOTW + (255,))
        sauropod(d, 160, 1210, 0.35); trex(d, 930, 1220, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        for n in range(3):
            rr_ = (R * 0.5 + n * 160 + u * 200) % 900
            d.arc([P(540 - rr_), P(1100 - rr_ * 0.5), P(540 + rr_), P(1100 + rr_ * 0.5)], 180, 360, fill=(255, 240, 200, int(220 * (1 - rr_ / 900))), width=I(8))
        # bombas atómicas que se multiplican
        nb = int(1 + 23 * clamp(u / 2.2))
        for n in range(nb):
            bx = 150 + (n % 8) * 112; by = 470 + (n // 8) * 130
            bomb_icon(d, bx, by, 0.65)
        counter(d, lambda v: f"x {int(v):,}", 540, 870, t, st(4) + 0.2, 2.2, 74, YEL, 4500000000)
        text(d, (540, 950), "BOMBAS ATÓMICAS", 44, WHITE, stroke=6)
        if u > 2.6: stamp(img, "TODO ARDE A 1,000 km", 540, 1270, t, st(4) + 2.6, size=56, face=MAG, rot=-3)
    elif i == 5:
        k = clamp(u / (en(5) - st(5)))
        d = ImageDraw.Draw(img, "RGBA")
        for yy in range(240, 1360, 20):
            f = (yy - 240) / 1120
            d.rectangle([0, P(yy), P(W), P(yy + 21)], fill=_grad([(0, (8, 20, 40)), (0.6, (20, 70, 90)), (1, (4, 14, 20))], f) + (255,))
        if u < 2.4:
            w = eo(clamp(u / 1.8))
            # ola gigante entrando desde la izquierda
            crest = -300 + 760 * w
            pts = [(0, P(1350))]
            for x in range(0, W + 20, 20):
                hgt = 900 * math.exp(-((x - crest) / 260) ** 2) + 100
                pts.append((P(x), P(1350 - hgt * (1 if x < crest else 1))))
            pts.append((P(W), P(1350)))
            # relleno detrás de la cresta
            pts2 = [(0, P(1350)), (0, P(450))] + [(P(x), P(1350 - (1000 if x < crest else 900 * math.exp(-((x - crest) / 260) ** 2) + 100))) for x in range(0, W + 20, 20)] + [(P(W), P(1350))]
            d.polygon(pts2, fill=(20, 110, 150, 255))
            d.line([pts2[k_] for k_ in range(2, len(pts2) - 1)], fill=(200, 250, 255, 255), width=I(14))
            skyscraper(d, 860, 1350, 0.33)
            ftext(img, (860, 1350 - 1000 * 0.33 - 50), "RASCACIELOS", 40, WHITE, stroke=6)
            arrow_dim(d, 120, 1340, 120, 360, YEL)
            ftext(img, (290, 420), "1.5 km", 80, YEL, stroke=8)
        else:
            pill(img, 540, 380, "3 DE CADA 4 ESPECIES", 56, t, st(5) + 2.4, face=MAG, fg=WHITE)
            for n in range(4):
                x = 160 + n * 255; y = 900
                lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
                dl.ellipse([P(x - 115), P(y - 115), P(x + 115), P(y + 115)], fill=(255, 255, 255, 30), outline=TEAL + (255,), width=I(6))
                if n % 2 == 0: sauropod(dl, x + 20, y + 10, 0.28, col=LIME)
                else: trex(dl, x - 30, y + 20, 0.42, col=LIME)
                a = clamp((u - 2.6 - n * 0.25) / 0.2)
                if n < 3 and a > 0: cross_out(dl, x, y, 80 * a)
                img.alpha_composite(lay)
            counter(ImageDraw.Draw(img, "RGBA"), lambda v: f"{int(v)} %", 540, 1180, t, st(5) + 2.6, 1.2, 130, YEL, 75)
    elif i == 6:
        jungle_bg(img, t, hz=1180, burn=0.4)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 400, "¿QUÉ ANIMAL", 76, t, st(6) + 0.1, face=YEL)
        pill(img, 540, 530, "SOBREVIVIÓ?", 76, t, st(6) + 0.25, face=YEL)
        for k, (lbl, col) in enumerate((("¿?", TEAL), ("¿?", FIRE), ("¿?", MAG))):
            a = clamp((u - 0.7 - k * 0.25) / 0.3)
            if a > 0:
                x = 270 + k * 270
                lay = layer(); dl = ImageDraw.Draw(lay)
                dl.ellipse([P(x - 90), P(660), P(x + 90), P(840)], fill=(6, 20, 18, 235), outline=col + (255,), width=I(8))
                text(dl, (x, 750), lbl, 76, col, stroke=6)
                place(img, lay, x, 750, back(a))
        ftext(img, (540, 930), "DÍMELO EN 1 PALABRA", 54, WHITE, a=255 * clamp((u - 1.5) / 0.3), stroke=7)
        trex(d, 300, 1170, 0.6, look=0.5 + 0.5 * math.sin(t * 2))
        if t > en(6) - 1.5: pill(img, 600, 1250, "SÍGUEME · PARTE 2", 62, t, en(6) - 1.5, face=MAG, fg=WHITE)

IMPACT_LIST = [en(0) - 0.9, st(3) + 0.25, st(4) + 2.6, st(5) + 0.9, st(5) + 2.6]
