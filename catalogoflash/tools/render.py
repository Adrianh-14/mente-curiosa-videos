# Uso: python3 tools/render.py <nombre> preview [t1 t2 ...]   -> proyectos/<nombre>/sheet.jpg
#      python3 tools/render.py <nombre> full                   -> proyectos/<nombre>/frames/*.jpg
import json, sys, os
from playwright.sync_api import sync_playwright
from PIL import Image
CF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "preview"
P = os.path.join(CF, "proyectos", name); os.chdir(P)
D = json.load(open("durs.json")); L = json.load(open("script.json"))
logo = os.path.join(CF, "brand", "logo.png")
if os.path.exists(logo):
    chip = '<img src="../../brand/logo.png" style="height:50px;width:auto;border-radius:10px">'
    big = '<img src="../../brand/logo.png" style="max-width:460px;max-height:280px;width:auto;height:auto;filter:drop-shadow(0 0 60px rgba(255,255,255,.35))">'
else:  # sin logo oficial: solo el nombre en texto, NUNCA un icono inventado
    chip = ""; big = ""
html = open("promo.html", encoding="utf-8").read().replace("__DURS__", json.dumps(D)).replace("__LINES__", json.dumps(L, ensure_ascii=False))
html = html.replace("__LOGO_CHIP__", chip).replace("__LOGO_BIG__", big)
open("_build.html", "w", encoding="utf-8").write(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.join(P, "_build.html")); pg.wait_for_timeout(800)
    T = pg.evaluate("window.TOTAL"); print("TOTAL", round(T, 2))
    if mode == "preview":
        tl = [float(x) for x in sys.argv[3:]] or [T * k / 13 + 0.6 for k in range(14)]
        ims = []
        for t in tl:
            pg.evaluate(f"render({t})"); pg.screenshot(path="_f.png"); ims.append(Image.open("_f.png").convert("RGB").resize((270, 480)))
        cols = 7; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save("sheet.jpg", quality=85); print("sheet:", os.path.join(P, "sheet.jpg"))
    else:
        os.makedirs("frames", exist_ok=True); n = int(T * 30)
        for i in range(n):
            pg.evaluate(f"render({i / 30})"); pg.screenshot(path=f"frames/{i:05d}.jpg", type="jpeg", quality=92)
        print("frames", n)
    if errs: print("ERRORES JS:", errs[:5])
    b.close()
