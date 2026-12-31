# SIN INTERNET — "¿Qué pasaría si…?" se apaga internet en todo el planeta (corre dentro de engine/viral.py)
# Paleta: apagón — negro grafito con rejilla de datos ámbar, alertas rojo neón, pantallas blanco frío
# (distinta del cian polar de deshielo y de la nebulosa esmeralda/magenta de magnetar)
AMB = (255, 176, 20); AMBD = (120, 76, 10); ALERT = (255, 52, 72); SCR = (225, 240, 255); SCRB = (120, 190, 255)
GRAPH = (16, 16, 20); STEEL = (70, 74, 86); CREAM = (255, 246, 228); BSOD = (16, 96, 214); SEA = (4, 26, 48)

_BG = {}
def dark_bg(img, warm=0.0):
    key = round(warm, 2)
    if key not in _BG:
        w, h = 270, 480
        y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        base = np.array([12, 12, 16.0]) * (1 - y[..., None] * 0.4) + np.array([26, 22, 20.0]) * (y[..., None] * 0.4)
        g = np.exp(-((x * 1.1) ** 2 + ((y - 0.46) * 2.2) ** 2))[..., None]
        arr = base + g * np.array([60, 38, 8.0]) * (0.5 + warm)
        im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        for gx in range(0, W + 1, 90): d.line([P(gx), 0, P(gx), P(H)], fill=AMB + (16,), width=I(2))
        for gy in range(0, H + 1, 90): d.line([0, P(gy), P(W), P(gy)], fill=AMB + (16,), width=I(2))
        _BG[key] = im
    img.paste(_BG[key], (0, 0))

RD = np.random.RandomState(4)
PK = [(RD.randint(0, 12) * 90, RD.rand() * H, 60 + 120 * RD.rand(), RD.rand() * 9) for _ in range(26)]
def packets(img, t, alive=1.0):
    """paquetes de datos corriendo por la rejilla; alive<1 = se van apagando"""
    d = ImageDraw.Draw(img, "RGBA")
    for n, (x, y, sp, ph) in enumerate(PK):
        if n / len(PK) > alive: continue
        yy = 240 + (y + sp * t) % 1130
        a = int(150 + 90 * math.sin(t * 4 + ph))
        d.line([P(x), P(yy - 40), P(x), P(yy)], fill=AMB + (a // 3,), width=I(4))
        d.ellipse([P(x - 5), P(yy - 5), P(x + 5), P(yy + 5)], fill=AMB + (a,))

def wifi(d, x, y, s, col, a=255, bars=3):
    for k in range(bars):
        r = (40 + 46 * k) * s
        d.arc([P(x - r), P(y - r), P(x + r), P(y + r)], 225, 315, fill=col + (a,), width=I(20 * s))
    d.ellipse([P(x - 14 * s), P(y - 14 * s), P(x + 14 * s), P(y + 14 * s)], fill=col + (a,))

def xmark(d, x, y, r, col=ALERT, w=22):
    d.line([P(x - r), P(y - r), P(x + r), P(y + r)], fill=col + (255,), width=I(w))
    d.line([P(x - r), P(y + r), P(x + r), P(y - r)], fill=col + (255,), width=I(w))

def handset(d, x, y, s, screen=SCR, off=False):
    d.rounded_rectangle([P(x - 120 * s), P(y - 240 * s), P(x + 120 * s), P(y + 240 * s)], P(36 * s), fill=(24, 24, 30, 255), outline=STEEL + (255,), width=I(6 * s))
    d.rounded_rectangle([P(x - 104 * s), P(y - 218 * s), P(x + 104 * s), P(y + 218 * s)], P(24 * s), fill=((14, 14, 18) if off else screen) + (255,))
    d.rounded_rectangle([P(x - 30 * s), P(y - 210 * s), P(x + 30 * s), P(y - 196 * s)], P(7 * s), fill=(24, 24, 30, 255))

def card(d, x, y, s, rot=0):
    a = math.radians(rot); c, si = math.cos(a), math.sin(a)
    def Q(px, py): return (P(x + (px * c - py * si) * s), P(y + (px * si + py * c) * s))
    d.polygon([Q(-170, -105), Q(170, -105), Q(170, 105), Q(-170, 105)], fill=(255, 196, 60, 255))
    d.polygon([Q(-170, -60), Q(170, -60), Q(170, -25), Q(-170, -25)], fill=(40, 30, 20, 255))
    d.polygon([Q(-130, 10), Q(-70, 10), Q(-70, 55), Q(-130, 55)], fill=(230, 230, 210, 255))
    for k in range(4): d.polygon([Q(-20 + k * 48, 70), Q(14 + k * 48, 70), Q(14 + k * 48, 82), Q(-20 + k * 48, 82)], fill=(120, 80, 20, 255))

def monitor(d, x, y, w, h, state):
    """state: 0 = encendido normal, 1 = pantalla azul de error"""
    d.rounded_rectangle([P(x - w / 2), P(y - h / 2), P(x + w / 2), P(y + h / 2)], P(10), fill=(30, 30, 36, 255), outline=STEEL + (255,), width=I(4))
    col = BSOD if state else (40, 60, 80)
    d.rectangle([P(x - w / 2 + 10), P(y - h / 2 + 10), P(x + w / 2 - 10), P(y + h / 2 - 10)], fill=col + (255,))
    if state:
        text(d, (x - w * 0.22, y - h * 0.12), ":(", int(h * 0.36), WHITE, stroke=0)
        for k in range(3): d.rectangle([P(x - w / 2 + 24), P(y + h * 0.1 + k * h * 0.11), P(x - w / 2 + 24 + (w - 60) * (0.9 - 0.2 * k)), P(y + h * 0.1 + k * h * 0.11 + h * 0.05)], fill=(200, 220, 255, 220))
    else:
        for k in range(3): d.rectangle([P(x - w / 2 + 24), P(y - h * 0.25 + k * h * 0.18), P(x - w / 2 + 24 + (w - 60) * (0.5 + 0.15 * k)), P(y - h * 0.25 + k * h * 0.18 + h * 0.07)], fill=SCRB + (200,))
    d.rectangle([P(x - 10), P(y + h / 2), P(x + 10), P(y + h / 2 + 20)], fill=STEEL + (255,))

def SCENE(i, img, t, q):
    u = t - st(i)
    if i == 0:
        dark_bg(img, 0.3)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 540, 860
        # la Tierra de noche con las luces apagándose y wifi tachado encima
        put_sphere(img, cx, cy, 330, t * 0.25 + 2.2, "earth", light=(0.9, -0.2, 0.3), night_lights=True, atmo=(255, 150, 40))
        d = ImageDraw.Draw(img, "RGBA")
        RS = np.random.RandomState(7)
        for k in range(26):
            an = RS.rand() * 6.28; rr = RS.rand() * 300
            px, py = cx + math.cos(an) * rr, cy + math.sin(an) * rr * 0.9
            off = u > 0.25 + k * 0.08
            if not off:
                glow(d, px, py, 16, AMB, 200, 4); d.ellipse([P(px - 6), P(py - 6), P(px + 6), P(py + 6)], fill=CREAM + (255,))
            elif u < 0.25 + k * 0.08 + 0.25:
                glow(d, px, py, 22, ALERT, 160, 4)
        d = ImageDraw.Draw(img, "RGBA")
        pul = 0.5 + 0.5 * math.sin(t * 7)
        glow(d, cx, cy - 40, 160, ALERT, int(60 + 50 * pul), 6)
        wifi(d, cx, cy + 40, 1.6, WHITE)
        xmark(d, cx + 150, cy - 150, 60, ALERT, 26)
        text(d, (540, 300), "¿QUÉ PASARÍA SI…", 80, CREAM, stroke=8)
        pill(img, 540, 410, "SE APAGA INTERNET", 54, t, 0.0, face=AMB, fg=INK)
        if t > en(0) - 0.8: stamp(img, "¡SIN SEÑAL!", 540, 1260, t, en(0) - 0.8, size=82, rot=-5, face=ALERT)
    elif i == 1:
        dark_bg(img, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        # multitud de pantallas que se apagan en ola
        cols, rows = 14, 13
        wave = (u - 0.3) / 3.2
        for r in range(rows):
            for c in range(cols):
                x = 95 + c * 68; y = 560 + r * 58
                f = (c / cols * 0.6 + r / rows * 0.4)
                on = f > wave
                if on:
                    d.rounded_rectangle([P(x - 18), P(y - 26), P(x + 18), P(y + 26)], P(6), fill=SCRB + (255,))
                    d.rounded_rectangle([P(x - 14), P(y - 22), P(x + 14), P(y + 22)], P(4), fill=SCR + (255,))
                else:
                    d.rounded_rectangle([P(x - 18), P(y - 26), P(x + 18), P(y + 26)], P(6), fill=(40, 40, 48, 255))
                    if f > wave - 0.06: d.ellipse([P(x - 6), P(y - 6), P(x + 6), P(y + 6)], fill=ALERT + (255,))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"{int(v):,} MILLONES", 540, 330, t, st(1) + 0.2, 2.4, 92, AMB, 6000)
        text(d, (540, 440), "DE PERSONAS", 50, CREAM, stroke=6)
        timechip(img, "EN 1 SEGUNDO", t, st(1) + 0.4, y=1340 - 60, col=ALERT) if u < 2.9 else None
        if u > 2.9: stamp(img, "¡DESCONECTADOS!", 540, 1270, t, st(1) + 2.9, size=74, rot=4, face=ALERT)
    elif i == 2:
        dark_bg(img, 0.2)
        packets(img, t, 0.2)
        d = ImageDraw.Draw(img, "RGBA")
        # teléfono sin conexión a la izquierda, terminal de pago a la derecha
        hx, hy = 330, 800
        handset(d, hx, hy, 1.0, screen=(30, 34, 44))
        for k, lab in enumerate(["MENSAJES", "MAPAS", "REDES"]):
            yy = hy - 120 + k * 120
            ap = clamp((u - 0.2 - k * 0.45) / 0.3)
            d.rounded_rectangle([P(hx - 88), P(yy - 44), P(hx + 88), P(yy + 44)], P(18), fill=(54, 58, 72, 255))
            text(d, (hx, yy), lab, 34, (170, 176, 190), stroke=0)
            if ap > 0: xmark(d, hx + 70, yy - 30, 22 * ap, ALERT, 10)
        # terminal de pago
        tx, ty = 760, 900
        d.rounded_rectangle([P(tx - 150), P(ty - 260), P(tx + 150), P(ty + 260)], P(36), fill=(44, 46, 56, 255), outline=STEEL + (255,), width=I(6))
        bad = u > 2.6
        d.rounded_rectangle([P(tx - 118), P(ty - 220), P(tx + 118), P(ty - 70)], P(14), fill=((90, 12, 20) if bad else (20, 40, 30)) + (255,))
        text(d, (tx, ty - 145), "ERROR" if bad else "...", 50, ALERT if bad else (120, 255, 160), stroke=0)
        for r in range(3):
            for c in range(3):
                d.rounded_rectangle([P(tx - 100 + c * 70), P(ty - 30 + r * 70), P(tx - 50 + c * 70), P(ty + 20 + r * 70)], P(10), fill=(80, 84, 98, 255))
        k = eo(clamp((u - 1.4) / 0.8))
        card(d, tx, ty - 420 + 160 * k + (8 * math.sin(t * 60) if bad else 0), 0.62, rot=-8)
        if bad: glow(d, tx, ty - 145, 140, ALERT, 70, 5)
        if u > 3.2: stamp(img, "¡RECHAZADA!", 540, 1270, t, st(2) + 3.2, size=80, rot=-4, face=ALERT)
        text(d, (540, 330), "SIN INTERNET…", 84, CREAM, stroke=8)
    elif i == 3:
        dark_bg(img, 0.0)
        d = ImageDraw.Draw(img, "RGBA")
        # corte del océano: dos continentes y cables por el fondo con pulsos de luz
        d.rectangle([P(0), P(560), P(W), P(1370)], fill=SEA + (255,))
        for k in range(6):
            yy = 560 + k * 130; d.rectangle([P(0), P(yy), P(W), P(yy + 130)], fill=(4, 26 - k * 3, 48 - k * 5, 255))
        for k in range(8):
            xw = (k * 160 + t * 60) % 1240 - 80
            d.arc([P(xw - 60), P(540), P(xw + 60), P(590)], 0, 180, fill=(120, 190, 255, 140), width=I(5))
        d.polygon([(0, P(470)), (P(190), P(500)), (P(250), P(640)), (P(220), P(1370)), (0, P(1370))], fill=(60, 52, 40, 255))
        d.polygon([(P(W), P(460)), (P(880), P(510)), (P(830), P(660)), (P(860), P(1370)), (P(W), P(1370))], fill=(60, 52, 40, 255))
        d.polygon([(P(230), P(1240)), (P(540), P(1290)), (P(850), P(1240)), (P(850), P(1370)), (P(230), P(1370))], fill=(34, 30, 26, 255))
        for c in range(4):
            pts = []
            for s in range(41):
                f = s / 40; x = 230 + 620 * f; y = 700 + c * 40 + (480 - c * 50) * math.sin(math.pi * f) ** 0.6
                pts.append((x, y))
            d.line([(P(x), P(y)) for x, y in pts], fill=(AMBD if c % 2 else (90, 70, 40)) + (255,), width=I(10))
            for pk in range(3):
                f = ((t * 0.45 + c * 0.21 + pk / 3) % 1); n = int(f * 40)
                x, y = pts[n]
                glow(d, x, y, 22, AMB, 220, 5); d.ellipse([P(x - 8), P(y - 8), P(x + 8), P(y + 8)], fill=CREAM + (255,))
        d = ImageDraw.Draw(img, "RGBA")
        counter(d, lambda v: f"+{int(v)} %", 540, 330, t, st(3) + 0.2, 2.4, 120, AMB, 99)
        text(d, (540, 445), "DE LOS DATOS ENTRE CONTINENTES", 42, CREAM, stroke=6)
        if u > 3.6: stamp(img, "¡BAJO EL MAR!", 540, 1300, t, st(3) + 3.6, size=76, rot=4, face=ALERT)
    elif i == 4:
        dark_bg(img, 0.1)
        d = ImageDraw.Draw(img, "RGBA")
        # muro de monitores que caen en pantalla azul uno tras otro
        RS = np.random.RandomState(12); order = RS.permutation(20)
        for n in range(20):
            r, c = divmod(n, 4)
            x = 180 + c * 240; y = 600 + r * 140
            state = 1 if u > 0.6 + order[n] * 0.13 else 0
            monitor(d, x, y, 200, 112, state)
        d = ImageDraw.Draw(img, "RGBA")
        timechip(img, "JULIO 2024", t, st(4) + 0.1, y=330, col=AMB)
        counter(d, lambda v: f"{v:.1f} MILLONES", 540, 450, t, st(4) + 0.6, 2.8, 84, WHITE, 8.5)
        if u > 3.5: stamp(img, "¡UN SOLO ERROR!", 540, 1300, t, st(4) + 3.5, size=74, rot=-4, face=ALERT)
    elif i == 5:
        dark_bg(img, 0.2)
        d = ImageDraw.Draw(img, "RGBA")
        # tablero de salidas del aeropuerto: todo CANCELADO
        bx0, bx1, by0 = 70, 1010, 300
        d.rounded_rectangle([P(bx0), P(by0), P(bx1), P(by0 + 560)], P(20), fill=(10, 10, 12, 255), outline=STEEL + (255,), width=I(6))
        text(d, (540, by0 + 50), "SALIDAS", 52, AMB, stroke=0)
        cities = ["MADRID", "MIAMI", "LONDRES", "SÍDNEY", "TOKIO", "PARÍS", "NUEVA YORK"]
        for k, cname in enumerate(cities):
            yy = by0 + 120 + k * 62
            d.line([P(bx0 + 20), P(yy - 30), P(bx1 - 20), P(yy - 30)], fill=(40, 40, 46, 255), width=I(2))
            text(d, (bx0 + 40, yy), cname, 40, CREAM, anchor="lm", stroke=0)
            can = u > 0.2 + k * 0.22
            text(d, (bx1 - 40, yy), "CANCELADO" if can else "A TIEMPO", 40, ALERT if can else (120, 255, 160), anchor="rm", stroke=0)
        # barra: menos del 1 %
        if u > 2.2:
            a = eo(clamp((u - 2.2) / 0.6))
            y0 = 980
            text(d, (540, y0), "COMPUTADORAS CON WINDOWS", 40, CREAM, stroke=5)
            d.rounded_rectangle([P(90), P(y0 + 40), P(990), P(y0 + 130)], P(20), fill=(50, 54, 66, 255))
            d.rounded_rectangle([P(90), P(y0 + 40), P(90 + max(26, 9 * a)), P(y0 + 130)], P(20), fill=ALERT + (255,))
            glow(d, 104, y0 + 85, 40, ALERT, 160, 4)
            text(d, (540, y0 + 86), "AFECTADAS: MENOS DEL 1 %", 44, WHITE, stroke=6)
        if u > 3.6: stamp(img, "¡Y FUE SOLO EL 1 %!", 540, 1290, t, st(5) + 3.6, size=70, rot=4, face=ALERT)
    elif i == 6:
        dark_bg(img, 0.4)
        packets(img, t, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (540, 320), "¿CUÁNTOS DÍAS", 96, CREAM, stroke=9)
        text(d, (540, 435), "AGUANTARÍAS SIN INTERNET?", 64, AMB, stroke=8)
        # calendario con días que pasan
        cx, cy = 540, 850
        d.rounded_rectangle([P(cx - 230), P(cy - 250), P(cx + 230), P(cy + 250)], P(36), fill=(240, 236, 226, 255))
        d.rounded_rectangle([P(cx - 230), P(cy - 250), P(cx + 230), P(cy - 130)], P(36), fill=ALERT + (255,))
        d.rectangle([P(cx - 230), P(cy - 170), P(cx + 230), P(cy - 130)], fill=ALERT + (255,))
        text(d, (cx, cy - 190), "DÍAS SIN WIFI", 44, WHITE, stroke=0)
        for k in (-120, 120): d.rounded_rectangle([P(cx + k - 16), P(cy - 280), P(cx + k + 16), P(cy - 220)], P(10), fill=STEEL + (255,))
        n = 1 + int(min(29, max(0, u - 0.2) * 9))
        text(d, (cx, cy + 60), str(n), 230, INK, stroke=0)
        wifi(d, cx + 250, cy + 230, 0.8, AMB)
        xmark(d, cx + 300, cy + 170, 30, ALERT, 12)
        if t < en(6) - 1.5: pill(img, 540, 1260, "DIME EL NÚMERO", 66, t, st(6) + 0.6, face=AMB, fg=INK)
        else: pill(img, 540, 1260, "SÍGUEME PARA MÁS", 66, t, en(6) - 1.5, face=ALERT, fg=WHITE)

IMPACT_LIST = [en(0) - 0.8, st(1) + 2.9, st(2) + 3.2, st(3) + 3.6, st(4) + 3.5, st(5) + 3.6]
