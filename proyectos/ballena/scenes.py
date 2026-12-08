# BALLENA (Parte 1) — escenas premium (se ejecuta dentro de engine/viral.py)
BLUE_W = (78, 112, 158); HUMP = (52, 58, 76); SPERM = (92, 90, 100); KRILL = (255, 120, 90)
_SEA = {}

class _FD:
    """ImageDraw que normaliza cajas (para ballenas volteadas)."""
    def __init__(self, d): self.d = d
    def __getattr__(self, n): return getattr(self.d, n)
    @staticmethod
    def _b(xy):
        (a, b), (c, e) = xy[0], xy[1]
        return [min(a, c), min(b, e), max(a, c), max(b, e)]
    def ellipse(self, xy, **kw): self.d.ellipse(self._b(xy), **kw)
    def arc(self, xy, s0, s1, **kw):
        if xy[0][0] > xy[1][0]: s0, s1 = 180 - s1, 180 - s0
        self.d.arc(self._b(xy), s0, s1, **kw)

def sea(img, t, dark=0.0, rays=1.0):
    key = round(dark * 20) / 20
    if key not in _SEA:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None]; x = np.linspace(-1, 1, Wp)[None, :]
        top = np.array([40, 150, 200.0]) * (1 - key) + np.array([4, 20, 46.0]) * key
        mid = np.array([10, 70, 130.0]) * (1 - key) + np.array([2, 8, 24.0]) * key
        bot = np.array([3, 18, 50.0]) * (1 - key) + np.array([0, 2, 8.0]) * key
        f1 = np.clip(y / 0.45, 0, 1)[..., None]; f2 = np.clip((y - 0.45) / 0.4, 0, 1)[..., None]
        arr = top * (1 - f1) + mid * f1
        arr = arr * (1 - f2) + bot * f2 + 0 * x[..., None]
        vig = np.clip(1.1 - 0.35 * x ** 2, 0.6, 1)[..., None]
        _SEA[key] = Image.fromarray(np.clip(arr * vig, 0, 255).astype("uint8")).convert("RGBA")
    img.paste(_SEA[key], (0, 0))
    if rays > 0 and dark < 0.8:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(7):
            x0 = 80 + k * 160 + 40 * math.sin(t * 0.6 + k * 1.3); w = 40 + 25 * math.sin(k * 2.1)
            a = int((40 + 25 * math.sin(t * 1.2 + k)) * rays * (1 - dark))
            dl.polygon([(P(x0 - w), P(200)), (P(x0 + w), P(200)), (P(x0 + w * 3 - 260), P(1400)), (P(x0 - w * 3 - 260), P(1400))], fill=(200, 240, 255, a))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(18))))
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.RandomState(7)
    for k in range(40):  # partículas en suspensión
        x = r.rand() * W; y = (r.rand() * 1200 + 250 - t * (8 + 14 * r.rand())) % 1150 + 250
        rr = 1.5 + 2.5 * r.rand()
        d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=(200, 230, 255, int(90 * (1 - 0.6 * dark))))

def surface(img, t, y=330):
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(P(x), P(y + 10 * math.sin(x / 60 + t * 2.4) + 6 * math.sin(x / 23 - t * 3))) for x in range(0, W + 20, 20)]
    d.polygon([(0, 0), (P(W), 0)] + pts[::-1], fill=(150, 215, 245, 255))
    d.line(pts, fill=(235, 250, 255, 255), width=I(8))

def bubbles(d, t, x, y, n=8, spread=40, a=220):
    for k in range(n):
        yy = y - ((t * 120 + k * 37) % 300); xx = x + spread * math.sin(k * 2.3 + t * 3) * 0.6
        rr = 5 + (k % 3) * 4
        d.ellipse([P(xx - rr), P(yy - rr), P(xx + rr), P(yy + rr)], outline=(220, 245, 255, a), width=I(3))

def _prof(kind, u):
    if kind == "sperm":
        if u > 0.6: return 118
        return 16 + 102 * math.sin(math.pi / 2 * u / 0.6) ** 1.1
    hm = 135 if kind == "hump" else 112
    if u < 0.62: return 16 + (hm - 16) * math.sin(math.pi / 2 * u / 0.62) ** 1.2
    return hm - (hm - 52) * ((u - 0.62) / 0.38) ** 2

def whale(img, x, y, s, t, kind="blue", mouth=0.0, flip=False, rot=0, pouch=0.0, alpha=1.0):
    """Ballena de perfil; cabeza a la derecha (flip=True la pone a la izquierda)."""
    col = {"blue": BLUE_W, "hump": HUMP, "sperm": SPERM}[kind]
    fx = -1 if flip else 1; N = 48; Lh = 500
    wav = lambda u: 26 * math.sin(t * 2.6) * (1 - u) ** 2.2
    def Q(px, py): return (P(x + fx * px * s), P(y + py * s))
    top, bot = [], []
    for j in range(N + 1):
        u = j / N; px = -Lh + 2 * Lh * u; h = _prof(kind, u); w = wav(u)
        hb = h + (pouch * 70 * math.sin(math.pi * clamp((u - 0.4) / 0.55)) if u > 0.4 else 0)
        if kind == "sperm" and u > 0.6: hb = h * 0.86
        top.append((px, -h * 0.82 + w)); bot.append((px, hb + w))
    lay = layer(); d = _FD(ImageDraw.Draw(lay, "RGBA")); OUT = (12, 18, 30, 255)
    hu = 0.72 if kind != "sperm" else 0.66; hj = int(hu * N)
    hx, hyy = bot[hj][0], (8 if kind != "sperm" else 70)
    ang = math.radians((38 if kind != "sperm" else 55) * mouth)
    def rotp(p):
        dx, dy = p[0] - hx, p[1] - hyy
        return (hx + dx * math.cos(ang) - dy * math.sin(ang), hyy + dx * math.sin(ang) + dy * math.cos(ang))
    # aletas caudales
    tx, ty = top[0][0], (top[0][1] + bot[0][1]) / 2
    fl = 14 * math.sin(t * 2.6 + 0.8)
    for sgn in (-1, 1):
        d.polygon([Q(tx + 30, ty), Q(tx - 70, ty + sgn * 95 + fl), Q(tx - 110, ty + sgn * 110 + fl), Q(tx - 40, ty + sgn * 30)], fill=_shade(col, 0.85) + (255,), outline=OUT, width=I(4 * s))
    snout = (Lh + (12 if kind == "sperm" else 0), 6 if kind != "sperm" else 0)
    upper_mouth = [(hx + (snout[0] - hx) * f, hyy + (snout[1] - hyy) * f) for f in np.linspace(0, 1, 8)]
    jaw = [p for p in bot[hj:]] if kind != "sperm" else [(hx + (Lh - 20 - hx) * f, 112 + 4 * math.sin(f * 3)) for f in np.linspace(0, 1, 8)]
    if mouth > 0.02:
        jr = [rotp(p) for p in jaw]; ur = [rotp(p) for p in upper_mouth]
        d.polygon([Q(*p) for p in upper_mouth + ur[::-1]], fill=(90, 20, 34, 255))
        d.polygon([Q(*p) for p in upper_mouth[2:] + [rotp(upper_mouth[-1])]], fill=(150, 40, 60, 255))
        if kind in ("blue", "hump"):
            for k in range(14):  # barbas
                p = upper_mouth[1] if k == 0 else (hx + (snout[0] - hx) * k / 14, hyy + (snout[1] - hyy) * k / 14)
                d.line([Q(*p), Q(p[0], p[1] + 40 * mouth)], fill=(40, 30, 30, 255), width=I(5 * s))
    body = (top + list(reversed(upper_mouth)) + list(reversed(bot[:hj + 1])) if mouth > 0.02 else top + list(reversed(bot))) if kind != "sperm" else top + [(Lh + 12, -50), (Lh + 16, 40), (Lh, 100)] + list(reversed(bot))
    d.polygon([Q(*p) for p in body], fill=col + (255,), outline=OUT, width=I(5 * s))
    # vientre claro
    belly = [(p[0], p[1] - (p[1] - q[1]) * 0.35) for p, q in zip(bot, top)]
    bl = [Q(*p) for p in bot[4:hj + (1 if kind != "sperm" else N - hj)]] + [Q(*p) for p in reversed(belly[4:hj + (1 if kind != "sperm" else N - hj)])]
    d.polygon(bl, fill=_shade(col, 1.35) + (255,))
    if kind in ("blue", "hump"):
        for k in range(7):  # pliegues ventrales
            f = 0.15 + k * 0.11
            pts = [(p[0], p[1] - (p[1] - q[1]) * f * 0.3) for p, q in zip(bot[int(0.45 * N):hj + 1], top[int(0.45 * N):hj + 1])]
            d.line([Q(*p) for p in pts], fill=_shade(col, 0.95) + (255,), width=I(3 * s))
    # brillo dorsal
    d.line([Q(p[0], p[1] + 14) for p in top[8:N - 3]], fill=_shade(col, 1.3) + (200,), width=I(7 * s))
    # textura moteada / arrugas
    r = np.random.RandomState(3 if kind == "blue" else 5)
    for k in range(40):
        u = 0.1 + 0.8 * r.rand(); j = int(u * N); px = top[j][0]; py = top[j][1] + (bot[j][1] - top[j][1]) * (0.1 + 0.4 * r.rand())
        rr = 6 + 10 * r.rand()
        if kind == "sperm": d.arc([Q(px - rr * 2, py - rr), Q(px + rr * 2, py + rr)], 200, 340, fill=_shade(col, 0.78) + (255,), width=I(3 * s))
        else: d.ellipse([Q(px - rr, py - rr * 0.6), Q(px + rr, py + rr * 0.6)], fill=_shade(col, 1.18) + (255,))
    # aleta dorsal
    j = int(0.3 * N); px, py = top[j]
    d.polygon([Q(px - 40, py + 6), Q(px + 10, py - (34 if kind == "blue" else 26)), Q(px + 36, py + 4)], fill=col + (255,), outline=OUT, width=I(4 * s))
    if kind == "hump":
        for k in range(6):  # tubérculos
            px2 = 300 + k * 32; py2 = top[int((px2 + Lh) / (2 * Lh) * N)][1] + 8
            d.ellipse([Q(px2 - 7, py2 - 7), Q(px2 + 7, py2 + 7)], fill=_shade(col, 1.4) + (255,))
    # mandíbula inferior
    jw = [rotp(p) for p in jaw] if mouth > 0.02 else jaw
    um = [rotp(p) for p in upper_mouth] if mouth > 0.02 else upper_mouth
    if kind == "sperm":
        d.polygon([Q(*p) for p in jw + [(jw[-1][0], jw[-1][1] - 18)] + [(p[0], p[1] - 18) for p in reversed(jw)]], fill=_shade(col, 1.3) + (255,), outline=OUT, width=I(4 * s))
        if mouth > 0.1:
            for p in jw[2:]: d.polygon([Q(p[0] - 7, p[1] - 18), Q(p[0], p[1] - 38), Q(p[0] + 7, p[1] - 18)], fill=(250, 245, 230, 255))
    elif mouth > 0.02:
        d.polygon([Q(*p) for p in um + jw[::-1]], fill=_shade(col, 1.2) + (255,), outline=OUT, width=I(5 * s))
    else:
        d.line([Q(*p) for p in upper_mouth], fill=OUT, width=I(5 * s))
    # aleta pectoral
    j = int(0.62 * N); px, py = bot[j]; py -= 20; sw = 18 * math.sin(t * 2.2)
    pl = 260 if kind == "hump" else 120
    pc = (225, 230, 240) if kind == "hump" else _shade(col, 0.9)
    d.polygon([Q(px + 30, py), Q(px - pl * 0.85, py + pl * 0.55 + sw), Q(px - pl * 0.95, py + pl * 0.5 + sw), Q(px - 20, py - 8)], fill=pc + (255,), outline=OUT, width=I(4 * s))
    # ojo
    ex = Lh * (0.62 if kind != "sperm" else 0.55); ey = 46 if kind != "sperm" else 20
    d.ellipse([Q(ex - 11, ey - 9), Q(ex + 11, ey + 9)], fill=OUT)
    d.ellipse([Q(ex - 3, ey - 6), Q(ex + 4, ey - 1)], fill=(255, 255, 255, 230))
    if kind != "sperm":
        d.ellipse([Q(Lh * 0.28 - 14, top[int(0.64 * N)][1] - 4), Q(Lh * 0.28 + 14, top[int(0.64 * N)][1] + 6)], fill=OUT)  # espiráculo
    place(img, lay, x, y, 1.0, rot, alpha)

def diver(img, x, y, s, t, rot=0, legs=None):
    astronaut(img, x, y, s, rot=rot, arms=0.75, legs=0.4 + 0.3 * math.sin(t * 6) if legs is None else legs, suitc=(255, 200, 60), t=t)

def krill(d, t, x, y, n=40, spread=180, tx=None, ty=None, k=0.0):
    r = np.random.RandomState(12)
    for j in range(n):
        ox, oy = (r.rand() - 0.5) * 2 * spread, (r.rand() - 0.5) * spread
        px, py = x + ox + 6 * math.sin(t * 4 + j), y + oy + 6 * math.cos(t * 3 + j)
        if tx is not None:
            f = clamp(k * 1.4 - r.rand() * 0.4); px += (tx - px) * f; py += (ty - py) * f
            if f >= 0.99: continue
        d.ellipse([P(px - 5), P(py - 3), P(px + 5), P(py + 3)], fill=KRILL + (230,))

def follow_pill(img, t, t0):
    pill(img, 540, 1250, "→ SÍGUEME · PARTE 2 MAÑANA", 40, t, t0, face=CYAN)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sea(img, t, 0.1)
        k = eo(clamp(t / (en(0) - 0.9)))
        mo = eo(clamp((t - 0.9) / 1.4)) * (1 - eo(clamp((t - (en(0) - 0.7)) / 0.4)))
        dv = clamp((t - (en(0) - 1.1)) / 0.4)
        whale(img, 1750 - 1050 * k, 860, 1.15, t, "blue", mouth=mo, flip=True, rot=-4, pouch=0.4 * clamp((t - (en(0) - 0.8)) / 0.4))
        if dv < 1:
            dd = ImageDraw.Draw(img, "RGBA"); bubbles(dd, t, 280, 880, 6, 30)
            diver(img, 280 + 60 * dv, 950 + 10 * math.sin(t * 2) + 30 * dv, 0.46 * (1 - 0.7 * dv), t, rot=-10 + 60 * dv)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 210, 470, "PARTE 1", 58, t, 0.3, face=RED, fg=WHITE)
        follow_pill(img, t, 1.0)
        if t > en(0) - 0.8: stamp(img, "¡TE TRAGA!", 700, 1100, t, en(0) - 0.8, size=88, rot=-6)
    elif i == 1:
        sea(img, t, 0.15)
        k = eo(clamp(u / 1.4))
        whale(img, 540 + 160 * (1 - k), 720, 0.95, t, "blue")
        d = ImageDraw.Draw(img, "RGBA")
        rk = eo(clamp((u - 1.0) / 1.2))
        if rk > 0:
            d.line([P(65), P(930), P(65 + 950 * rk), P(930)], fill=YEL + (255,), width=I(6))
            for xx in (65, 65 + 950 * rk): d.line([P(xx), P(905), P(xx), P(955)], fill=YEL + (255,), width=I(6))
        counter(d, lambda v: f"{int(round(v))} METROS", 540, 1010, t, st(1) + 1.0, 1.2, 84, YEL, 33)
        if u > 2.2:  # comparación: autobús y persona
            bk = back((u - 2.2) / 0.4)
            d.rounded_rectangle([P(150), P(1190 - 110 * bk), P(150 + 300 * bk), P(1190)], P(16), fill=(255, 200, 60, 255), outline=INK + (255,), width=I(4))
            for wx in (200, 400):
                if bk > 0.9: d.ellipse([P(wx - 22), P(1172), P(wx + 22), P(1216)], fill=INK + (255,))
            if bk > 0.9: text(d, (300, 1150), "BUS 12 M", 38, INK, stroke=0)
            figure(img, 560, 1150, 0.28 * bk, col=(255, 90, 90))
            d = ImageDraw.Draw(img, "RGBA")
            if bk > 0.9: text(d, (560, 1240), "TÚ", 40, WHITE)
        if u > 3.0: pill(img, 540, 1310, "150 TONELADAS", 50, t, st(1) + 3.0, face=CYAN)
        if u > 4.6: stamp(img, "¡EL MÁS GRANDE DE LA HISTORIA!", 540, 430, t, st(1) + 4.6, size=50, rot=-3)
    elif i == 2:
        sea(img, t, 0.2)
        mo = eo(clamp((u - 0.3) / 1.0)); pk = eo(clamp((u - 0.9) / 1.6))
        d0 = ImageDraw.Draw(img, "RGBA")
        krill(d0, t, 720, 760, 60, 220, 380, 790, pk)
        whale(img, 380 - 80 * pk, 800, 0.95, t, "blue", mouth=mo * (1 - 0.7 * clamp((u - 3.6) / 0.5)), pouch=pk, rot=-6)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(round(v))} TONELADAS", 540, 420, t, st(2) + 0.6, 2.0, 92, YEL, 110)
        if u > 1.4: text(d, (540, 510), "DE AGUA EN UN BOCADO", 50, WHITE, a=255 * clamp((u - 1.4) / 0.3))
        if u > 2.8:
            diver(img, 860, 1120, 0.3, t, rot=-20)
            stamp(img, "¡TÚ CABRÍAS!", 540, 1290, t, st(2) + 3.1, size=74, rot=4)
    elif i == 3:
        sea(img, t, 0.35, rays=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        # embudo: boca enorme → garganta estrecha
        fx = lambda yy: 380 * (1 - clamp((yy - 360) / 380)) ** 1.6 + 46
        left = [(540 - fx(yy), yy) for yy in range(360, 1260, 20)]; right = [(540 + fx(yy), yy) for yy in range(360, 1260, 20)]
        d.polygon([(P(a), P(b)) for a, b in left + right[::-1]], fill=(120, 30, 50, 255), outline=(20, 8, 14, 255))
        d.polygon([(P(a + 26), P(b)) for a, b in left[2:]] + [(P(a - 26), P(b)) for a, b in right[2:][::-1]], fill=(70, 14, 28, 255))
        text(d, (540, 420), "BOCA", 54, WHITE)
        for j in range(16):  # el kril pasa
            yy = 560 + ((u * 260 + j * 52) % 700); xx = 540 + (fx(yy) - 40) * 0.6 * math.sin(j * 1.7)
            d.ellipse([P(xx - 7), P(yy - 4), P(xx + 7), P(yy + 4)], fill=KRILL + (255,))
        if u < 3.0:
            by = 610 + 40 * abs(math.sin(u * 4.5))
            diver(img, 540, by, 0.36, t, rot=180 + 10 * math.sin(t * 7), legs=0.8)
            d = ImageDraw.Draw(img, "RGBA")
            if u > 1.0:
                glow(d, 540, 820, 46, RED, 160)
                d.line([P(505), P(785), P(575), P(855)], fill=RED + (255,), width=I(14)); d.line([P(575), P(785), P(505), P(855)], fill=RED + (255,), width=I(14))
                text(d, (540, 920), "GARGANTA", 46, RED)
            pill(img, 830, 1130, "SOLO KRIL ✓", 42, t, st(3) + 0.6, face=KRILL)
        else:
            fk = eo(clamp((u - 3.0) / 0.9))
            diver(img, 540 + 300 * fk, 610 - 230 * fk, 0.36, t, rot=180 + 540 * fk, legs=0.9)
            d = ImageDraw.Draw(img, "RGBA")
            speedlines(d, t, 12, WHITE, a=120)
            stamp(img, "¡TE ESCUPE!", 540, 1150, t, st(3) + 3.1, size=88, rot=-5)
    elif i == 4:
        sea(img, t, 0.1)
        surface(img, t, 300)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 540, 440, "2021 · HISTORIA REAL", 54, t, st(4) + 0.2, face=YEL)
        secs = int(40 * clamp((u - 0.8) / 3.4))
        if u < 4.3:
            rise = eo(clamp(u / 1.4))
            whale(img, 560, 1300 - 330 * rise, 0.85, t, "hump", mouth=0.0, rot=-72)
            d = ImageDraw.Draw(img, "RGBA")
            if u > 0.9: pill(img, 270, 760, "BUZO ADENTRO", 40, t, st(4) + 0.9, face=YEL)
            if u > 0.8: timechip(img, f"0:{secs:02d}", t, st(4) + 0.8, y=1240, col=RED)
        else:
            fk = eo(clamp((u - 4.3) / 0.8))
            whale(img, 560, 970, 0.85, t, "hump", mouth=0.6 * (1 - fk * 0.5), rot=-72)
            diver(img, 600 - 260 * fk, 520 - 120 * math.sin(math.pi * fk) + 60 * fk, 0.38, t, rot=360 * fk)
            d = ImageDraw.Draw(img, "RGBA")
            bubbles(d, t, 400, 700, 10, 80)
            timechip(img, "0:40", t, st(4) + 0.8, y=1240, col=RED)
            if u > 4.8: stamp(img, "¡SALIÓ VIVO!", 540, 1100, t, st(4) + 4.8, size=80, face=(40, 170, 90), rot=-4)
    elif i == 5:
        dk = eo(clamp(u / 4.0))
        sea(img, t, 0.4 + 0.55 * dk, rays=1 - dk)
        dv = eo(clamp(u / 6.0))
        whale(img, 470, 760 + 40 * math.sin(t * 0.8), 0.9, t, "sperm", mouth=0.5 + 0.2 * math.sin(t * 2), rot=-14 - 6 * dv)
        d = ImageDraw.Draw(img, "RGBA")
        pill(img, 470, 420, "CACHALOTE", 62, t, st(5) + 0.2, face=YEL)
        depth_gauge(img, 2000 * dv, 2000, col=CYAN, y0=440, y1=1300)
        items = [("4 CÁMARAS", (255, 150, 60)), ("ÁCIDOS", (140, 230, 90)), ("0% OXÍGENO", RED)]
        for j, (lab, c) in enumerate(items):
            t0 = st(5) + 1.8 + j * 1.1
            if t > t0: pill(img, 300 + (j % 2) * 300, 1040 + j * 80, lab, 44, t, t0, face=c, fg=INK if j < 2 else WHITE)
        if u > 5.6: stamp(img, "¡SIN SALIDA!", 470, 600, t, st(5) + 5.6, size=84, rot=-5)
    elif i == 6:
        sea(img, t, 0.05)
        surface(img, t, 300)
        whale(img, 540 + 30 * math.sin(t * 0.7), 760, 0.8, t, "blue", flip=True)
        diver(img, 300 + 20 * math.sin(t), 570, 0.3, t, rot=-70)
        d = ImageDraw.Draw(img, "RGBA")
        bubbles(d, t, 330, 520, 6, 30)
        pill(img, 540, 430, "¿TÚ NADARÍAS AQUÍ?", 56, t, st(6) + 0.2, face=YEL)
        share_plane(img, t, st(6) + 1.6, y=1010)
        if t > en(6) - 1.8: pill(img, 540, 1320, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.8, face=RED, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 4.6, st(2) + 3.1, st(3) + 3.1, st(4) + 4.8, st(5) + 5.6]
