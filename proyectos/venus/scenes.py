# VENUS — escenas premium (se ejecuta dentro de engine/viral.py)
VO = (255, 170, 60); VY = (255, 214, 110); LEAD = (150, 156, 170)
_VS = {}
def venus_sky(img, dark=0.0, heat=0.0):
    key = (round(dark, 2), round(heat, 2))
    if key not in _VS:
        Wp, Hp = W * K, H * K
        y = np.linspace(0, 1, Hp)[:, None, None]
        top = np.array([70, 28, 10.0]); mid = np.array([190, 95, 30.0]); hz = np.array([255, 200, 110.0])
        f1 = np.clip(y / 0.55, 0, 1); f2 = np.clip((y - 0.45) / 0.15, 0, 1) ** 1.5
        arr = top * (1 - f1) + mid * f1
        arr = arr * (1 - f2) + hz * f2
        arr = arr * (1 - 0.6 * dark) + np.array([60, 0, 0.0]) * heat
        arr = arr + np.zeros((1, Wp, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).convert("RGBA")
        n = np.random.RandomState(4).rand(Hp // 96, Wp // 96)
        n = Image.fromarray((n * 255).astype("uint8")).resize((Wp, Hp), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
        haze = Image.new("RGBA", im.size, (255, 220, 150, 0)); haze.putalpha(n.point(lambda v: int(v * 0.22)))
        im.alpha_composite(haze)
        if len(_VS) > 8: _VS.clear()
        _VS[key] = im
    img.paste(_VS[key], (0, 0))

def venus_ground(img, t, y0=1080, glowk=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(0, P(H))] + [(P(x), P(y0 + 18 * math.sin(x / 140) + 10 * math.sin(x / 47))) for x in range(0, W + 20, 20)] + [(P(W), P(H))]
    d.polygon(pts, fill=(110, 52, 22, 255))
    r = np.random.RandomState(9)
    for k in range(14):  # losas de roca basáltica
        x = r.rand() * W; y = y0 + 40 + r.rand() * 300; w = 90 + 120 * r.rand(); h = 18 + 16 * r.rand()
        d.polygon([(P(x - w), P(y)), (P(x - w * 0.6), P(y - h)), (P(x + w * 0.7), P(y - h * 0.8)), (P(x + w), P(y + 4))], fill=(150, 78, 34, 255))
        d.line([P(x - w), P(y), P(x + w), P(y + 4)], fill=(70, 30, 12, 255), width=I(4))
    if glowk > 0:
        lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
        for k in range(6):
            dl.rectangle([0, P(y0 - 40 + k * 20), P(W), P(y0 - 20 + k * 20)], fill=(255, 120, 40, int(40 * glowk)))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(20))))
    # calor ondulante
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    for k in range(8):
        yy = y0 - 60 - k * 70 - (t * 60) % 70
        pts2 = [(P(x), P(yy + 8 * math.sin(x / 40 + t * 4 + k))) for x in range(0, W + 20, 20)]
        dl.line(pts2, fill=(255, 230, 180, 40), width=I(4))
    img.alpha_composite(lay)

def cloud_band(img, t, speed=1.0, dens=1.0, dark=0.0):
    lay = layer(); dl = ImageDraw.Draw(lay, "RGBA")
    r = np.random.RandomState(12)
    for k in range(34):
        x = r.rand() * W; base = r.rand() * 1700; rr = 120 + 160 * r.rand()
        y = (base - t * 520 * speed * (0.6 + 0.6 * r.rand())) % 1900 - 120
        c = (int(240 - 50 * dark - 30 * r.rand()), int(205 - 60 * dark - 30 * r.rand()), int(120 - 50 * dark), int(150 * dens))
        dl.ellipse([P(x - rr), P(y - rr * 0.45), P(x + rr), P(y + rr * 0.45)], fill=c)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(P(18))))

def lander(img, x, y, s, t=0, heat=0.0):
    lay = layer(); d = ImageDraw.Draw(lay)
    OUT = (20, 16, 14, 255)
    def R(a, b, c, e): return [P(x + a * s), P(y + b * s), P(x + c * s), P(y + e * s)]
    d.ellipse(R(-150, 70, 150, 130), fill=OUT); d.ellipse(R(-142, 74, 142, 124), fill=(150, 150, 160, 255))  # anillo de aterrizaje
    for sx in (-1, 1): d.line([P(x + sx * 110 * s), P(y + 96 * s), P(x + sx * 60 * s), P(y + 20 * s)], fill=OUT, width=I(14 * s))
    d.ellipse(R(-96, -90, 96, 90), fill=OUT); d.ellipse(R(-88, -82, 88, 82), fill=(215, 215, 225, 255))  # esfera
    d.chord(R(-88, -82, 88, 82), 300, 120, fill=(170, 172, 185, 255))
    d.ellipse(R(-150, -132, 150, -82), fill=OUT); d.ellipse(R(-142, -128, 142, -88), fill=(235, 236, 244, 255))  # disco
    d.rectangle(R(-10, -230, 10, -125), fill=OUT); d.rectangle(R(-5, -226, 5, -125), fill=(220, 220, 230, 255))
    d.ellipse(R(-22, -250, 22, -214), fill=(255, 80, 70, 255), outline=OUT, width=I(4 * s))
    d.ellipse(R(-40, -30, 0, 10), fill=(30, 50, 80, 255), outline=OUT, width=I(4 * s))
    d.arc(R(-34, -24, -8, 2), 200, 280, fill=(200, 230, 255, 255), width=I(4 * s))
    if heat > 0:
        tint = Image.new("RGBA", lay.size, (255, 90, 30, 0)); tint.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55 * heat)))
        lay.alpha_composite(tint)
    img.alpha_composite(lay)

def lead_bar(img, x, y, melt):
    d = ImageDraw.Draw(img, "RGBA")
    h = 110 * (1 - 0.75 * melt); w = 220 + 140 * melt
    d.ellipse([P(x - w / 2 - 40 * melt), P(y - 16), P(x + w / 2 + 40 * melt), P(y + 26)], fill=(120, 126, 140, 255))
    d.rounded_rectangle([P(x - 110 + 30 * melt), P(y - h), P(x + 110 - 30 * melt), P(y + 4)], P(12 + 40 * melt), fill=LEAD + (255,), outline=(60, 64, 74, 255), width=I(5))
    d.line([P(x - 80 + 30 * melt), P(y - h + 16), P(x + 40), P(y - h + 16)], fill=(220, 225, 235, 255), width=I(6))
    if melt < 0.4: text(d, (x, y - h / 2), "Pb", 54, (60, 64, 74), stroke=0)
    for k in range(3):
        if melt > 0.2 + k * 0.15:
            dx = x - 60 + k * 60; dl = 30 + 60 * clamp((melt - 0.2 - k * 0.15) * 3)
            d.rounded_rectangle([P(dx - 9), P(y), P(dx + 9), P(y + dl)], P(9), fill=LEAD + (255,))

def arrow(d, x0, y0, x1, y1, col, w=16):
    d.line([P(x0), P(y0), P(x1), P(y1)], fill=col + (255,), width=I(w))
    a = math.atan2(y1 - y0, x1 - x0); L_ = 40
    pts = [(x1 + math.cos(a) * 10, y1 + math.sin(a) * 10), (x1 - math.cos(a - 0.5) * L_, y1 - math.sin(a - 0.5) * L_), (x1 - math.cos(a + 0.5) * L_, y1 - math.sin(a + 0.5) * L_)]
    d.polygon([(P(px), P(py)) for px, py in pts], fill=col + (255,))

def bar(img, y, label, val, frac, col, t, t0):
    a = clamp((t - t0) / 0.3)
    if a <= 0: return
    d = ImageDraw.Draw(img, "RGBA")
    text(d, (120, y - 70), label, 60, WHITE, anchor="lm")
    d.rounded_rectangle([P(120), P(y - 30), P(960), P(y + 40)], P(35), fill=(30, 14, 8, 255))
    f = frac * eo(clamp((t - t0) / 1.4))
    d.rounded_rectangle([P(120), P(y - 30), P(120 + 840 * max(0.06, f)), P(y + 40)], P(35), fill=col + (255,))
    text(d, (max(330, 120 + 840 * f - 24), y + 5), f"{int(val * eo(clamp((t - t0) / 1.4)))} días", 52, INK, anchor="rm", stroke=0)

def SCENE(i, img, t, q):
    d = ImageDraw.Draw(img, "RGBA"); u = t - st(i)
    if i == 0:
        sky(img, t, 0)
        put_sphere(img, 540, 1240, 520, t * 0.05, kind="venus", atmo=(255, 200, 120), light=(-0.5, -0.4, 0.77))
        k = eo(clamp(t / (en(0) - 0.8)))
        cx, cy = 860 - 320 * k, 470 + 330 * k
        if t > en(0) - 0.8:
            kk = eo(clamp((t - en(0) + 0.8) / 0.8)); cy += 160 * kk
        glow(d, cx, cy + 40, 60 + 30 * k, (255, 150, 60), int(120 * k))
        capsule(d, cx, cy, 0.75, heat=k)
        text(d, (540, 330), "SUPONGAMOS QUE…", 82, YEL, stroke=8)
        pill(img, 260, 470, "VENUS", 58, t, 1.0, face=VO)
        if t > en(0) - 0.8: stamp(img, "¡ATERRIZA!", 540, 620, t, en(0) - 0.8, size=84, rot=-6)
    elif i == 1:
        venus_sky(img, dark=0.15)
        cloud_band(img, t, 1.0, 1.0)
        capsule(d, 540 + 18 * math.sin(t * 3), 800, 1.1, heat=0.5)
        for k in range(16):
            r2 = (k * 73) % 100 / 100
            x = 120 + (k * 211) % 840; y = 260 + (r2 * 1100 + u * 900) % 1100
            d.ellipse([P(x - 9), P(y - 14), P(x + 9), P(y + 14)], fill=(190, 255, 90, 255))
        cloud_band(img, t * 1.3 + 3, 1.0, 0.6 * clamp(u / 2.5) + 0.3)
        pill(img, 540, 420, "H₂SO₄ · ÁCIDO SULFÚRICO", 50, t, st(1) + 0.4, face=(190, 255, 90))
        if u > 3.2: stamp(img, "¡NO VES NADA!", 540, 1230, t, st(1) + 3.2, size=84)
    elif i == 2:
        hk = eo(clamp((u - 0.3) / 2.0))
        venus_sky(img, heat=round(hk * 4) / 4)
        venus_ground(img, t, 1080, glowk=hk)
        thermo(d, 200, 760, 0.15 + 0.8 * hk, "", RED)
        counter(d, lambda v: f"{int(v)} °C", 560, 600, t, st(2) + 0.3, 2.0, 130, YEL, 460)
        lead_bar(img, 650, 1040, clamp((u - 2.0) / 2.0))
        if u > 3.2: stamp(img, "¡PLOMO DERRETIDO!", 540, 420, t, st(2) + 3.2, size=70, rot=4)
    elif i == 3:
        venus_sky(img, dark=0.25)
        venus_ground(img, t, 1180)
        sq = eo(clamp((u - 0.4) / 2.6))
        cx, cy = 540, 820
        for k in range(8):
            a = k * math.pi / 4 + 0.39
            r0 = 470 - 60 * sq + 18 * math.sin(t * 8 + k); r1 = r0 - 120
            arrow(d, cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.85, cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 0.85, YEL if k % 2 else ORANGE, 14)
        lander(img, cx, cy + 30, 1.3 - 0.1 * sq + 0.01 * math.sin(t * 30) * sq, t)
        counter(d, lambda v: f"×{int(v)}", 540, 380, t, st(3) + 0.3, 1.8, 130, YEL, 90)
        if u > 2.6: pill(img, 540, 1290, "= 1 KM DE OCÉANO ENCIMA", 50, t, st(3) + 2.6, face=CYAN)
    elif i == 4:
        venus_sky(img, dark=0.55)
        put_sphere(img, 540, 560, 190, t * 0.02, kind="venus", atmo=(255, 200, 120))
        bar(img, 960, "1 DÍA EN VENUS", 243, 1.0, VO, t, st(4) + 0.6)
        bar(img, 1180, "1 AÑO EN VENUS", 225, 225 / 243, CYAN, t, st(4) + 1.6)
        if u > 3.4: stamp(img, "¡DÍA > AÑO!", 800, 380, t, st(4) + 3.4, size=74, rot=6)
    elif i == 5:
        venus_sky(img, dark=0.2)
        k = eo(clamp((u - 0.2) / 3.4))
        sx, sy = 190 + 120 * k, 1060 - 520 * k
        glow2(img, sx, sy, 110, (255, 245, 200), 200, 8)
        d.ellipse([P(sx - 70), P(sy - 70), P(sx + 70), P(sy + 70)], fill=(255, 250, 225, 255))
        venus_ground(img, t, 1080)
        pill(img, 200, 1250, "OESTE", 54, t, st(5) + 0.4, face=YEL)
        pill(img, 880, 1250, "ESTE", 54, t, st(5) + 0.8, face=(60, 40, 40), fg=WHITE)
        an = -t * 90
        d.arc([P(640), P(330), P(1000), P(530)], an % 360, an % 360 + 280, fill=WHITE + (230,), width=I(10))
        arrow(d, 820 + 180 * math.cos(math.radians(an % 360)), 430 + 100 * math.sin(math.radians(an % 360)),
              820 + 180 * math.cos(math.radians(an % 360 - 12)), 430 + 100 * math.sin(math.radians(an % 360 - 12)), WHITE, 10)
        text(d, (820, 430), "AL REVÉS", 44, YEL)
        if u > 3.0: stamp(img, "¡SALE AL OESTE!", 540, 760, t, st(5) + 3.0, size=72, rot=-5)
    elif i == 6:
        venus_sky(img, heat=0.5)
        venus_ground(img, t, 1080, glowk=0.6)
        dead = st(6) + 2.6
        if t < dead + 0.3:
            lander(img, 540, 900, 0.9, t, heat=clamp(u / 2.6))
        mins = int(127 * clamp((u - 0.2) / 2.4))
        if t < dead + 0.6: timechip(img, f"{mins} MIN", t, st(6) + 0.2, y=420, col=RED)
        flash(d, 540, 900, t, dead, (255, 160, 60))
        if t > dead + 0.4:
            pill(img, 540, 400, "VENERA 13 · 1982", 52, t, dead + 0.4, face=YEL)
            share_plane(img, t, dead + 0.6, y=820)
        if t > en(6) - 1.4: text(d, (540, 1200), "SUPONGAMOS QUE…", 66, YEL, a=255 * clamp((t - en(6) + 1.4) / 0.4))

IMPACT_LIST = [en(0) - 0.8, st(1) + 3.2, st(2) + 3.2, st(4) + 3.4, st(5) + 3.0, st(6) + 2.6]
