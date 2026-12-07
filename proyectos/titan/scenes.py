# TITÁN (Parte 2) — escenas premium (se ejecuta dentro de engine/viral.py)
TO = (255, 160, 60); TY = (255, 205, 110); METH = (40, 60, 90)
_TS = {}
def titan_sky(img, dark=0.0, cold=0.0):
    key = (round(dark, 2), round(cold, 2))
    if key not in _TS:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None, None]
        top = np.array([60, 30, 12.0]); mid = np.array([175, 100, 40.0]); hz = np.array([235, 170, 90.0])
        f1 = np.clip(y / 0.55, 0, 1); f2 = np.clip((y - 0.42) / 0.2, 0, 1) ** 1.5
        arr = top * (1 - f1) + mid * f1
        arr = arr * (1 - f2) + hz * f2
        arr = arr * (1 - 0.55 * dark)
        arr = arr * (1 - 0.35 * cold) + np.array([40, 70, 120.0]) * 0.35 * cold
        arr = arr + np.zeros((1, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        n = np.random.RandomState(7).rand(Hp // 96, Wp // 96)
        n = Image.fromarray((n * 255).astype("uint8")).resize((Wp, Hp), Image.BICUBIC).filter(ImageFilter.GaussianBlur(34))
        haze = Image.new("RGBA", im.size, (255, 215, 160, 0)); haze.putalpha(n.point(lambda v: int(v * 0.25)))
        im.alpha_composite(haze)
        if len(_TS) > 8: _TS.clear()
        _TS[key] = im
    img.paste(_TS[key], (0, 0))

def titan_ground(img, t, y0=1100, lake=True, ripples=()):
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(0, P(H))] + [(P(x), P(y0 + 16 * math.sin(x / 130) + 8 * math.sin(x / 41))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=(92, 58, 34, 255))
    if lake:
        d.ellipse([P(380), P(y0 + 40), P(1260), P(y0 + 260)], fill=(30, 28, 40, 255))
        d.ellipse([P(400), P(y0 + 52), P(1240), P(y0 + 248)], fill=METH + (255,))
        for k in range(4):
            yy = y0 + 90 + k * 40
            d.line([P(520 + k * 30), P(yy), P(760 + k * 40), P(yy)], fill=(180, 150, 120, 120), width=I(4))
        for (rx, ry, r0) in ripples:
            d.ellipse([P(rx - r0), P(ry - r0 * 0.3), P(rx + r0), P(ry + r0 * 0.3)], outline=(220, 200, 170, int(200 * max(0, 1 - r0 / 90))), width=I(4))
    r = np.random.RandomState(11)
    for k in range(10):  # rocas de hielo
        x = r.rand() * 420; y = y0 + 60 + r.rand() * 280; w = 50 + 70 * r.rand(); h = 22 + 18 * r.rand()
        d.ellipse([P(x - w), P(y - h), P(x + w), P(y + h)], fill=(150, 120, 90, 255))
        d.ellipse([P(x - w * 0.6), P(y - h * 0.8), P(x + w * 0.2), P(y - h * 0.1)], fill=(190, 165, 130, 255))

def haze_drift(img, t, a=0.35):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(21)
    for k in range(16):
        x = (r.rand() * 1400 + t * 40 * (0.5 + r.rand())) % 1500 - 200; y = 260 + r.rand() * 900; rr = 160 + 160 * r.rand()
        dl.ellipse([P(x - rr), P(y - rr * 0.35), P(x + rr), P(y + rr * 0.35)], fill=(255, 200, 130, int(110 * a)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(24))))

def saturn(img, x, y, R, t):
    d = ImageDraw.Draw(img, "RGBA")
    def ring(front):
        for k, (rr, c) in enumerate(((2.25, (200, 180, 140)), (2.0, (235, 215, 170)), (1.7, (210, 190, 150)), (1.45, (240, 225, 185)))):
            box = [P(x - R * rr), P(y - R * rr * 0.28), P(x + R * rr), P(y + R * rr * 0.28)]
            d.arc(box, 0 if front else 180, 180 if front else 360, fill=c + (255,), width=I(R * 0.09))
    ring(False)
    put_sphere(img, x, y, R, t * 0.05, kind="venus", atmo=(255, 230, 170), light=(-0.6, -0.3, 0.74))
    d = ImageDraw.Draw(img, "RGBA")
    ring(True)

def titan_ball(img, x, y, R, t):
    put_sphere(img, x, y, R, t * 0.04, kind="venus", atmo=(255, 150, 50), light=(-0.5, -0.4, 0.77))
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    dl.ellipse([P(x - R), P(y - R), P(x + R), P(y + R)], fill=(230, 120, 30, 110))
    img.alpha_composite(lay)

def wings(img, x, y, s, flap, rot=0):
    lay = layer(); d = ImageDraw.Draw(lay)
    OUT = (20, 16, 24, 255)
    for sx in (-1, 1):
        tipy = y - (150 - 260 * flap) * s
        pts = [(x + sx * 30 * s, y - 40 * s), (x + sx * 420 * s, tipy), (x + sx * 380 * s, tipy + 70 * s), (x + sx * 260 * s, y + 20 * s), (x + sx * 30 * s, y + 40 * s)]
        d.polygon([(P(px), P(py)) for px, py in pts], fill=OUT)
        inner = [(x + sx * 40 * s, y - 28 * s), (x + sx * 400 * s, tipy + 10 * s), (x + sx * 366 * s, tipy + 62 * s), (x + sx * 252 * s, y + 12 * s), (x + sx * 40 * s, y + 30 * s)]
        d.polygon([(P(px), P(py)) for px, py in inner], fill=(255, 230, 120, 255))
        for k in range(1, 4):
            fx = x + sx * (40 + k * 90) * s
            d.line([P(fx), P(y - 20 * s + (tipy - y) * k / 4.2), P(fx - sx * 30 * s), P(y + 30 * s)], fill=(220, 150, 50, 255), width=I(5 * s))
    if rot: lay = lay.rotate(rot, center=(P(x), P(y)), resample=Image.BICUBIC)
    img.alpha_composite(lay)

def huygens(img, x, y, s, heat=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    OUT = (20, 16, 14, 255)
    d.ellipse([P(x - 130 * s), P(y - 46 * s), P(x + 130 * s), P(y + 46 * s)], fill=OUT)
    d.ellipse([P(x - 122 * s), P(y - 40 * s), P(x + 122 * s), P(y + 36 * s)], fill=(225, 200, 120, 255))
    d.chord([P(x - 122 * s), P(y - 40 * s), P(x + 122 * s), P(y + 36 * s)], 0, 180, fill=(180, 150, 80, 255))
    d.rounded_rectangle([P(x - 60 * s), P(y - 80 * s), P(x + 60 * s), P(y - 20 * s)], P(14 * s), fill=OUT)
    d.rounded_rectangle([P(x - 54 * s), P(y - 74 * s), P(x + 54 * s), P(y - 26 * s)], P(12 * s), fill=(210, 212, 222, 255))
    d.ellipse([P(x - 14 * s), P(y - 62 * s), P(x + 14 * s), P(y - 36 * s)], fill=(60, 140, 255, 255))

def drops(img, t, u, slow=1.0, n=22, ripples_out=None):
    d = ImageDraw.Draw(img, "RGBA")
    r = np.random.RandomState(33)
    for k in range(n):
        x = 80 + r.rand() * 920; ph = r.rand() * 900
        y = 260 + (ph + u * 170 * slow) % 900
        rr = 14 + 8 * r.rand()
        d.ellipse([P(x - rr * 0.8), P(y - rr), P(x + rr * 0.8), P(y + rr)], fill=(200, 225, 255, 230))
        d.polygon([(P(x - rr * 0.55), P(y - rr * 0.6)), (P(x), P(y - rr * 2.0)), (P(x + rr * 0.55), P(y - rr * 0.6))], fill=(200, 225, 255, 230))
        d.ellipse([P(x - rr * 0.35), P(y - rr * 0.5), P(x - rr * 0.05), P(y - rr * 0.1)], fill=(255, 255, 255, 255))

def compare_bar(img, y, label, pct, frac, col, t, t0):
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    text(d, (120, y - 70), label, 56, WHITE, anchor="lm")
    d.rounded_rectangle([P(120), P(y - 30), P(960), P(y + 40)], P(35), fill=(30, 16, 8, 255))
    f = frac * eo(clamp((t - t0) / 1.2))
    d.rounded_rectangle([P(120), P(y - 30), P(120 + 840 * max(0.07, f)), P(y + 40)], P(35), fill=col + (255,))
    text(d, (max(300, 120 + 840 * f - 24) if f > 0.3 else 120 + 840 * max(0.07, f) + 130, y + 5), f"{int(pct * eo(clamp((t - t0) / 1.2)))}%", 50, INK if f > 0.3 else WHITE, anchor="rm", stroke=0 if f > 0.3 else 5)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 0)
        saturn(img, 830, 560, 150, t)
        titan_ball(img, 420, 1220, 420, t)
        k = eo(clamp(t / (en(0) - 0.8)))
        cx, cy = 900 - 380 * k, 640 + 260 * k
        if t > en(0) - 0.8:
            kk = eo(clamp((t - en(0) + 0.8) / 0.8)); cy += 120 * kk
        d = ImageDraw.Draw(img, "RGBA")
        glow(d, cx, cy + 40, 50 + 30 * k, (255, 150, 60), int(120 * k))
        capsule(d, cx, cy, 0.7, heat=k)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 250, 470, "PARTE 2", 58, t, 0.3, face=RED, fg=WHITE)
        pill(img, 250, 570, "TITÁN", 58, t, 1.0, face=TO)
        if t > en(0) - 0.8: stamp(img, "¡ATERRIZA!", 640, 1300, t, en(0) - 0.8, size=80, rot=-6)
    elif i == 1:
        sky(img, t, 1, 0.1)
        k = eo(clamp((u - 0.2) / 0.8))
        titan_ball(img, 300, 760, 205, t)
        put_sphere(img, 790, 760 + 0 * k, 194, t * 0.03, kind="moon", atmo=(200, 200, 210))
        pill(img, 300, 1040, "TITÁN", 54, t, st(1) + 0.3, face=TO)
        pill(img, 790, 1040, "MERCURIO", 54, t, st(1) + 0.6, face=(170, 170, 180))
        if u > 1.4: stamp(img, "¡MÁS GRANDE!", 330, 480, t, st(1) + 1.4, size=70, rot=-5)
        hz = clamp((u - 2.2) / 1.2)
        if hz > 0: img.alpha_composite(Image.new("RGBA", img.size, (200, 110, 40, int(130 * hz))))
        if hz > 0: haze_drift(img, t, hz)
        if u > 2.6: pill(img, 540, 1250, "NEBLINA NARANJA", 56, t, st(1) + 2.6, face=YEL)
    elif i == 2:
        ck = eo(clamp((u - 0.3) / 2.0))
        titan_sky(img, dark=0.15, cold=round(ck * 4) / 4)
        titan_ground(img, t, 1120)
        snow(d, t, 50, 4, 200)
        astronaut(img, 760, 940, 0.72, arms=0.25 + 0.05 * math.sin(t * 9), legs=0.1, suitc=(236, 238, 244), t=t)
        if ck > 0.3:
            fr = layer(); df = ImageDraw.Draw(fr, "RGBA")
            for k in range(12):
                a = k * 0.52 + 0.3; rr = 150 + 20 * math.sin(k * 3)
                df.line([P(760 + math.cos(a) * rr * 0.6), P(900 + math.sin(a) * rr), P(760 + math.cos(a) * (rr + 40) * 0.6), P(900 + math.sin(a) * (rr + 40))], fill=(200, 235, 255, int(220 * ck)), width=I(6))
            img.alpha_composite(fr)
        d = ImageDraw.Draw(img, "RGBA")
        thermo(d, 190, 760, 0.85 - 0.75 * ck, "", CYAN)
        counter(d, lambda v: f"-{int(v)} °C", 560, 470, t, st(2) + 0.3, 2.0, 120, CYAN, 179)
        if u > 3.4: stamp(img, "¡CONGELADO!", 540, 1300, t, st(2) + 3.4, size=80, rot=4)
    elif i == 3:
        titan_sky(img, dark=0.25)
        titan_ground(img, t, 1180, lake=False)
        compare_bar(img, 520, "GRAVEDAD EN LA TIERRA", 100, 1.0, CYAN, t, st(3) + 0.2)
        compare_bar(img, 740, "GRAVEDAD EN TITÁN", 14, 0.14, TO, t, st(3) + 1.0)
        hop = abs(math.sin((u - 1.6) * 1.4)) if u > 1.6 else 0
        astronaut(img, 540, 1080 - 230 * hop, 0.55, arms=0.5 + 0.4 * hop, legs=0.3 + 0.3 * hop, t=t)
        if u > 3.3: pill(img, 540, 1300, "+ AIRE MÁS ESPESO", 54, t, st(3) + 3.3, face=YEL)
    elif i == 4:
        titan_sky(img, dark=0.1)
        titan_ground(img, t, 1200)
        haze_drift(img, t, 0.5)
        k = eo(clamp(u / 3.6))
        ax, ay = 200 + 640 * k, 1000 - 420 * k + 30 * math.sin(t * 3)
        flap = 0.5 + 0.5 * math.sin(t * 9)
        speedlines(d, t, 14, WHITE, dirx=1, a=120)
        wings(img, ax, ay - 30, 0.75, flap, rot=12)
        astronaut(img, ax, ay, 0.6, rot=-12, arms=0.9, legs=0.4, t=t)
        if u > 2.4: stamp(img, "¡VUELAS!", 540, 1300, t, st(4) + 2.4, size=96, rot=-6)
    elif i == 5:
        titan_sky(img, dark=0.35)
        rip = []
        for k in range(5):
            ph = (u * 0.8 + k * 0.37) % 1.0
            rip.append((560 + k * 120, 1210 + (k % 3) * 40, 10 + 80 * ph))
        titan_ground(img, t, 1100, ripples=rip)
        drops(img, t, u, slow=1.0)
        pill(img, 540, 420, "LLUVIA DE METANO · CH₄", 50, t, st(5) + 0.3, face=CYAN)
        if u > 1.4:
            d = ImageDraw.Draw(img, "RGBA")
            counter(d, lambda v: f"{int(v)}x MÁS LENTA", 540, 560, t, st(5) + 1.4, 1.2, 84, YEL, 5)
        if u > 3.6: pill(img, 540, 1300, "LAGOS DE METANO", 54, t, st(5) + 3.6, face=TO)
    elif i == 6:
        titan_sky(img, dark=0.2)
        titan_ground(img, t, 1140)
        land = st(6) + 2.2
        k = eo(clamp(u / 2.2))
        hy = 560 + 560 * k
        if t < land:
            chute(d, 540, hy - 260, 0.7)
        huygens(img, 540, hy, 1.3)
        if t > land: flash(ImageDraw.Draw(img, "RGBA"), 540, hy, t, land, (255, 220, 150))
        pill(img, 540, 400, "HUYGENS · 2005", 52, t, st(6) + 0.3, face=YEL)
        if t > land + 0.4:
            share_plane(img, t, land + 0.4, y=780)
        if t > en(6) - 1.6: text(d, (540, 1300), "SÍGUEME PARA LA PARTE 3", 58, YEL, a=255 * clamp((t - en(6) + 1.6) / 0.4))

IMPACT_LIST = [en(0) - 0.8, st(1) + 1.4, st(2) + 3.4, st(4) + 2.4, st(6) + 2.2]
