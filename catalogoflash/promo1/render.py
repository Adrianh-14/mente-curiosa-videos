# Uso: python3 render.py preview | full
import json, sys, os, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
D = json.load(open("durs.json")); L = json.load(open("script.json"))
html = open("promo.html", encoding="utf-8").read().replace("__DURS__", json.dumps(D)).replace("__LINES__", json.dumps(L, ensure_ascii=False))
open("_build.html", "w", encoding="utf-8").write(html)
mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto("file://" + os.path.join(here, "_build.html")); pg.wait_for_timeout(800)
    T = pg.evaluate("window.TOTAL"); print("TOTAL", T)
    if mode == "preview":
        tl = [float(x) for x in sys.argv[2:]] or [1.0, 2.8, 4.5, 6.5, 8.6, 10.5, 12.0, 14.0, 16.0, 18.0, 20.0, 22.5, 25.0, 27.5]
        ims = []
        for t in tl:
            pg.evaluate(f"render({t})"); pg.screenshot(path="_f.png"); ims.append(Image.open("_f.png").convert("RGB").resize((270, 480)))
        cols = 7; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save("sheet.jpg", quality=85)
    else:
        os.makedirs("frames", exist_ok=True)
        n = int(T * 30)
        for i in range(n):
            pg.evaluate(f"render({i / 30})"); pg.screenshot(path=f"frames/{i:05d}.jpg", type="jpeg", quality=92)
        print("frames", n)
    b.close()
