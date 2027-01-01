# AGUJERO NEGRO — "Supongamos que…" Parte 1 (corre dentro de engine/viral.py)
# Paleta: nebulosa vino/burdeos profundo, disco de acreción coral-rosa con borde interior blanco, acentos turquesa y crema
# (distinta del ámbar-grafito de sininternet, del cian polar de deshielo y del esmeralda/magenta de magnetar)
CORAL = (255, 110, 110); ROSE = (255, 170, 190); CREAM = (255, 240, 215); TEAL = (60, 230, 210)
WINE = (120, 20, 50); HOTW = (255, 250, 240); DEEPW = (10, 2, 8)

_VB = {}
def vino(img, seed=1, dark=0.0):
    if seed not in _VB:
        w, h = 270, 480
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        arr = np.zeros((h, w, 3)) + np.array(DEEPW, float)
        r = np.random.RandomState(300 + seed)
        cols = [(120, 20, 50), (70, 10, 60), (140, 50, 40)]
        for k in range(5):
            cx, cy = r.rand() * w, r.rand() * h; rr = 40 + r.rand() * 90
            g = np.exp(-(((xx - cx) ** 2 + ((yy - cy) * 0.7) ** 2) / (rr ** 2)))
            arr += g[..., None] * np.array(cols[k % 3], float) * (0.4 + 0.4 * r.rand())
        n = np.asarray(Image.fromarray((r.rand(30, 17) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        arr *= (0.6 + 0.65 * n)[..., None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        sl = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(sl)
        for k in range(380):
            sx, sy = r.rand() * W * K, r.rand() * H * K; m = r.rand() ** 5; rad = 1.2 + 5 * m
            tint = [(255, 255, 255), (255, 220, 225), (200, 255, 245)][k % 3]
            dd.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=tint + (int(80 + 170 * r.rand()),))
        gl = sl.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(gl); im.alpha_composite(sl)
        _VB[seed] = im
    img.paste(_VB[seed], (0, 0))
    if dark > 0: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * dark))))

def _disk(lay, cx, cy, r, t, half, tilt=0.28, a=1.0):
    d = ImageDraw.Draw(lay, "RGBA")
    for k in range(10, 0, -1):
        rr = r * (1.2 + k * 0.11)
        c = (int(255), int(110 + 13 * (10 - k)), int(110 + 12 * (10 - k)))
        al = int(a * (40 + 20 * (10 - k)) * (0.85 + 0.15 * math.sin(t * 3 + k)))
        box = [P(cx - rr * 1.55), P(cy - rr * tilt * 1.55), P(cx + rr * 1.55), P(cy + rr * tilt * 1.55)]
        if half == "back": d.arc(box, 180, 360, fill=c + (min(255, al),), width=I(9 * r / 100 + 2))
        else: d.arc(box, 0, 180, fill=c + (min(255, al),), width=I(9 * r / 100 + 2))
    # grumos que giran
    for j in range(16):
        an = t * 1.6 + j * 0.39
        s_ = math.sin(an)
        if (half == "front") != (s_ > 0): continue
        rr = r * (1.35 + (j % 4) * 0.28)
        x, y = cx + math.cos(an) * rr * 1.55, cy + s_ * rr * tilt * 1.55
        d.ellipse([P(x - 7), P(y - 4), P(x + 7), P(y + 4)], fill=HOTW + (int(220 * a),))

def bh(img, cx, cy, r, t, a=1.0, tilt=0.28, lens=True):
    """Agujero negro premium: disco trasero, anillo de fotones, lente superior, sombra y disco delantero."""
    d = ImageDraw.Draw(img, "RGBA")
    glow(d, cx, cy, r * 2.6, WINE, int(120 * a))
    glow(d, cx, cy, r * 1.7, CORAL, int(120 * a))
    lay = layer(); _disk(lay, cx, cy, r, t, "back", tilt, a)
    dl = ImageDraw.Draw(lay, "RGBA")
    # disco lenteado sobre la sombra (arco superior) y bajo ella
    for k in range(4 if lens else 0, 0, -1):
        rr = r * (1.06 + k * 0.05)
        dl.arc([P(cx - rr), P(cy - rr), P(cx + rr), P(cy + rr)], 195, 345, fill=(255, 160 + k * 15, 170 + k * 12, int(a * (60 + 45 * (4 - k)))), width=I(5 * r / 100 + 2))
        dl.arc([P(cx - rr * 0.92), P(cy - rr * 0.92), P(cx + rr * 0.92), P(cy + rr * 0.92)], 20, 160, fill=(255, 140, 150, int(a * 40 * (6 - k) / 6)), width=I(5 * r / 100 + 1))
    bl = lay.filter(ImageFilter.GaussianBlur(P(max(2, r * 0.05))))
    img.alpha_composite(bl); img.alpha_composite(lay)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([P(cx - r * 1.04), P(cy - r * 1.04), P(cx + r * 1.04), P(cy + r * 1.04)], outline=HOTW + (int(230 * a),), width=I(max(2, 4 * r / 100)))
    d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=(0, 0, 0, int(255 * a)))
    lay = layer(); _disk(lay, cx, cy, r, t, "front", tilt, a)
    bl = lay.filter(ImageFilter.GaussianBlur(P(max(2, r * 0.05))))
    img.alpha_composite(bl); img.alpha_composite(lay)

def astro_stretch(img, x, y, s, sy=1.0, sx=1.0, rot=0, tint=0.0, t=0, arms=0.8, legs=0.6):
    lay = layer()
    astronaut(lay, 540, 860, s, rot=rot, arms=arms, legs=legs, t=t)
    bb = lay.getbbox()
    if not bb: return
    cr = lay.crop(bb)
    if tint > 0:
        r_, g_, b_, a_ = cr.split()
        cr = Image.merge("RGBA", (r_.point(lambda v: min(255, int(v + 80 * tint))), g_.point(lambda v: int(v * (1 - 0.7 * tint))),
                                  b_.point(lambda v: int(v * (1 - 0.75 * tint))), a_))
    cr = cr.resize((max(2, int(cr.width * sx)), max(2, int(cr.height * sy))), Image.BICUBIC)
    img.alpha_composite(cr, (int(P(x) - cr.width / 2), int(P(y) - cr.height / 2)))

def marble(d, x, y, r, t):
    glow(d, x, y, r * 1.2, TEAL, 120)
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(40, 120, 200, 255), outline=HOTW + (255,), width=I(3))
    d.ellipse([P(x - r * 0.6), P(y - r * 0.2), P(x + r * 0.3), P(y + r * 0.5)], fill=(60, 190, 120, 255))
    d.ellipse([P(x - r * 0.55), P(y - r * 0.65), P(x - r * 0.15), P(y - r * 0.3)], fill=(255, 255, 255, 220))

def spiral(img, cx, cy, R, t):
    lay = layer(); d = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(8)
    for k in range(1000):
        arm = k % 2; f = r.rand() ** 0.7
        th = f * 4.6 + arm * math.pi + t * 0.06 + r.randn() * 0.17
        rr = f * R
        x, y = cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.5
        s = 2 + 3 * r.rand()
        c = ROSE if r.rand() > 0.35 else (200, 255, 245)
        d.ellipse([P(x - s), P(y - s), P(x + s), P(y + s)], fill=c + (int(110 + 130 * (1 - f)),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(3)))); img.alpha_composite(lay)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        vino(img, 1)
        bh(img, 540, 840, 175 + 6 * math.sin(t * 3), t)
        # astronauta en espiral hacia el horizonte
        k = eo(clamp(u / 2.8)); an = -0.6 + 2.2 * k
        rr = 430 - 190 * k
        ax, ay = 540 + math.cos(an) * rr, 840 - 330 + math.sin(an) * rr * 0.35 + 240 * k
        astro_stretch(img, ax, ay, 0.3, sy=1 + 0.5 * k, sx=1 - 0.25 * k, rot=-30 + 200 * k, t=t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "SUPONGAMOS QUE…", 82, ROSE, stroke=8)
        pill(img, 540, 435, "PARTE 1 · AGUJERO NEGRO", 46, t, 0.15, face=TEAL)
        stamp(img, "¡NI LA LUZ ESCAPA!", 540, 1260, t, en(0) - 0.8, size=76, face=CORAL)
    elif i == 1:
        vino(img, 2)
        k = eo(clamp((u - 0.5) / 2.4))
        R = 230 * (1 - k) + 16 * k
        put_sphere(img, 540, 800, R, t * 0.4, "earth")
        d = ImageDraw.Draw(img, "RGBA")
        if k > 0.98:
            bh(img, 370, 800, 60, t)
            d = ImageDraw.Draw(img, "RGBA")
            marble(d, 760, 800, 60, t)
            text(d, (370, 960), "TIERRA", 46, ROSE, stroke=6)
            text(d, (760, 960), "CANICA", 46, TEAL, stroke=6)
            text(d, (565, 800), "=", 90, CREAM, stroke=7)
        for j in range(8 if k < 0.9 else 0):
            an = j * math.pi / 4
            r0 = R + 120 - 40 * math.sin(t * 6); r1 = R + 40
            d.line([P(540 + math.cos(an) * r0), P(800 + math.sin(an) * r0), P(540 + math.cos(an) * r1), P(800 + math.sin(an) * r1)], fill=CREAM + (200,), width=I(8))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{max(2, int(12742 * (1 - v))):,} KM" if v < 0.999 else "< 2 CM", 540, 380, t, st(1) + 0.5, 2.4, 84, CREAM, 1.0)
        pill(img, 540, 1110, "DIÁMETRO DE LA TIERRA", 46, t, st(1) + 0.3, face=TEAL)
        stamp(img, "¡UNA CANICA!", 540, 1270, t, st(1) + 3.2, size=88, face=CORAL)
    elif i == 2:
        vino(img, 3)
        bh(img, 540, 1180, 70, t)
        d = ImageDraw.Draw(img, "RGBA")
        k = eo(clamp((u - 0.6) / 3.0))
        astro_stretch(img, 540, 720 + 90 * k, 0.5, sy=1 + 1.3 * k, sx=1 - 0.45 * k, rot=0, t=t, arms=0.2, legs=0.1)
        d = ImageDraw.Draw(img, "RGBA")
        # flechas: pies jalados más fuerte que la cabeza
        if k > 0.1:
            d.line([P(850), P(560), P(850), P(640)], fill=TEAL + (230,), width=I(8))
            d.polygon([(P(830), P(640)), (P(870), P(640)), (P(850), P(670))], fill=TEAL + (230,))
            d.line([P(850), P(900), P(850), P(1060)], fill=CORAL + (255,), width=I(14))
            d.polygon([(P(820), P(1060)), (P(880), P(1060)), (P(850), P(1110))], fill=CORAL + (255,))
            text(d, (850, 520), "CABEZA", 34, TEAL, stroke=5)
            text(d, (850, 1140), "PIES", 34, CORAL, stroke=5)
        pill(img, 540, 380, "AGUJERO DE 10 SOLES", 54, t, st(2) + 0.2, face=ROSE)
        stamp(img, "¡COMO UN FIDEO!", 540, 1300, t, st(2) + 3.4, size=84, face=CORAL)
    elif i == 3:
        vino(img, 4)
        spiral(img, 540, 820, 500, t)
        k = eo(clamp((u - 0.3) / 1.6))
        bh(img, 540, 820, 40 + 110 * k, t)
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} SOLES", 540, 390, t, st(3) + 0.3, 2.2, 78, CREAM, 4000000)
        pill(img, 540, 1110, "CENTRO DE LA VÍA LÁCTEA", 46, t, st(3) + 0.6, face=TEAL)
        stamp(img, "¡GIGANTE!", 540, 1270, t, st(3) + 2.7, size=96, face=CORAL)
    elif i == 4:
        vino(img, 5)
        # horizonte enorme abajo
        bh(img, 540, 1650, 620, t, tilt=0.12, lens=False)
        k = clamp(u / max(0.1, en(4) - st(4)))
        astro_stretch(img, 540 + 30 * math.sin(t * 1.5), 700 + 330 * eo(k), 0.45, rot=10 * math.sin(t * 2), t=t, arms=0.9, legs=0.7)
        d = ImageDraw.Draw(img, "RGBA")
        timechip(img, "3 HORAS DE CAÍDA", t, st(4) + 0.3, y=400, col=TEAL)
        stamp(img, "¡SIN SENTIR NADA!", 540, 560, t, st(4) + 3.0, size=72, face=CORAL, rot=4)
    elif i == 5:
        vino(img, 6, dark=0.35)
        bh(img, 540, 920, 280, t, tilt=0.22)
        d = ImageDraw.Draw(img, "RGBA")
        # afuera: astronauta congelado en el borde, cada vez más rojo
        rk = clamp((u - 0.5) / 4.5)
        astro_stretch(img, 540, 540, 0.34, rot=-8, tint=rk, t=0, arms=0.5, legs=0.4)
        d = ImageDraw.Draw(img, "RGBA")
        secs = min(12.8, max(0.0, (u - 0.2) * 12.8 / 2.4))
        text(d, (540, 900), f"{secs:.1f} s", 92, CREAM, stroke=8)
        pill(img, 540, 380, "ADENTRO: SIN SALIDA", 50, t, st(5) + 0.2, face=ROSE)
        if u > 3.0: pill(img, 540, 1130, "AFUERA TE VEN CONGELADO", 44, t, st(5) + 3.0, face=TEAL)
        stamp(img, "¡PARA SIEMPRE!", 540, 1285, t, st(5) + 4.2, size=86, face=CORAL)
    elif i == 6:
        vino(img, 7)
        bh(img, 250, 840, 55, t)
        bh(img, 760, 840, 130, t)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (250, 1040), "PEQUEÑO", 52, ROSE, stroke=6)
        text(d, (760, 1080), "GIGANTE", 52, TEAL, stroke=6)
        text(d, (470, 700), "¿O?", 70, CREAM, stroke=7)
        pill(img, 540, 380, "¿CUÁL ESCOGERÍAS TÚ?", 60, t, st(6) + 0.1, face=TEAL)
        pill(img, 540, 495, "DIME: PEQUEÑO O GIGANTE", 44, t, st(6) + 0.5, face=CREAM)
        if t > en(6) - 1.5: pill(img, 540, 1270, "SÍGUEME · PARTE 2", 60, t, en(6) - 1.5, face=CORAL, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.2, st(2) + 3.4, st(3) + 2.7, st(4) + 3.0, st(5) + 4.2, en(6) - 1.5]
