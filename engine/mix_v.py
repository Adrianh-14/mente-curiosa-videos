import sys, os, numpy as np, wave, soundfile as sf, importlib
name = sys.argv[1]; sys.argv = ["viral.py", name, "info"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
M = importlib.import_module("viral")
sr = 44100; Dt = M.TOTAL; n = int(sr * Dt); t = np.arange(n) / sr
mus = np.zeros(n); sfx = np.zeros(n); vox = np.zeros(n)
st, en = M.st, M.en
rs = np.random.RandomState(5)
def add(buf, at, sig):
    i = int(at * sr)
    if i >= n or i < 0: return
    m = min(len(sig), n - i); buf[i:i + m] += sig[:m]
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def E(d, k): y = np.arange(int(d * sr)) / sr; return y, np.exp(-y * k)
def whoosh(at, v=0.25):
    y = np.arange(int(0.45 * sr)) / sr; add(sfx, at - 0.2, v * lp(rs.randn(len(y)), 10) * np.sin(np.pi * y / 0.45) ** 2)
def boom(at, v=0.7):
    y, e = E(1.4, 3); add(sfx, at, v * (0.8 * np.sin(2 * np.pi * (45 + 70 * np.exp(-y * 12)) * y) * e + 0.4 * lp(rs.randn(len(y)), 60) * 4 * np.exp(-y * 5)))
def pop(at, v=0.3):
    y, e = E(0.1, 35); add(sfx, at, v * np.sin(2 * np.pi * (600 + 900 * y / 0.1) * y) * e)
def ding(at, v=0.25):
    for f, vv in ((1320, v), (1980, v * 0.5)):
        y, e = E(0.7, 5); add(sfx, at, vv * np.sin(2 * np.pi * f * y) * e)
def tick(at, v=0.15):
    y, e = E(0.03, 150); add(sfx, at, v * rs.randn(len(y)) * e)
def riser(at, d=1.5, v=0.2):
    y = np.arange(int(d * sr)) / sr; add(sfx, at, v * lp(rs.randn(len(y)), 4) * (y / d) ** 2 + v * 0.5 * np.sin(2 * np.pi * (200 + 600 * (y / d) ** 2) * y) * (y / d))
# music: 120 bpm trap-ish beat, minor
bpm = 120; b = 60 / bpm
roots = {"estratosfera": [98, 77.8, 116.5, 87.3], "elevador": [98, 77.8, 116.5, 87.3], "arenas": [110, 87.3, 130.8, 98], "everest": [98, 77.8, 116.5, 87.3], "rayo": [98, 77.8, 116.5, 87.3], "avion": [110, 87.3, 130.8, 98], "jupiter": [98, 77.8, 116.5, 87.3], "cavar": [110, 87.3, 130.8, 98], "marianas": [98, 77.8, 116.5, 87.3], "sintraje": [98, 77.8, 116.5, 87.3], "sol": [110, 87.3, 130.8, 98], "humanos": [98, 77.8, 116.5, 87.3], "negro": [98, 77.8, 116.5, 87.3], "animales": [123.5, 98, 146.8, 110], "historia": [110, 87.3, 130.8, 98], "espacio": [98, 77.8, 116.5, 87.3], "voyager": [98, 77.8, 116.5, 87.3], "gta": [110, 87.3, 130.8, 98], "hera": [98, 77.8, 116.5, 87.3], "luna": [110, 87.3, 130.8, 98], "cuerpo": [123.5, 98, 146.8, 110], "luz": [98, 77.8, 116.5, 87.3], "tierra": [110, 87.3, 130.8, 98], "datos": [123.5, 98, 146.8, 110], "agujero": [98, 77.8, 116.5, 87.3]}.get(name, [98, 77.8, 116.5, 87.3])
for k, bt in enumerate(np.arange(0, Dt, b / 2)):
    beat = k // 2; root = roots[(beat // 8) % 4]
    if k % 8 in (0, 3, 6) or (k % 16 == 11):
        y, e = E(0.4, 6); add(mus, bt, 0.5 * np.sin(2 * np.pi * (root / 2 + 60 * np.exp(-y * 30)) * y) * e)
    if k % 8 == 4:
        y, e = E(0.2, 18); add(mus, bt, 0.25 * lp(rs.randn(len(y)), 2) * e + 0.15 * np.sin(2 * np.pi * 190 * y) * e)
    y, e = E(0.05, 90); add(mus, bt, (0.06 if k % 2 else 0.035) * rs.randn(len(y)) * e)
    if k % 4 == 0:
        f = root * 4 * [1, 1.189, 1.498, 1.335][(k // 4) % 4]; y, e = E(0.5, 7)
        add(mus, bt, 0.08 * (np.sin(2 * np.pi * f * y) + 0.3 * np.sin(4 * np.pi * f * y)) * e)
pad = np.zeros(n)
for k, bt in enumerate(np.arange(0, Dt, b * 8)):
    root = roots[k % 4]; y = np.arange(int(b * 8 * sr)) / sr
    add(pad, bt, 0.05 * sum(np.sin(2 * np.pi * root * 2 * m * y) for m in (1, 1.189, 1.498)) * np.minimum(1, y / 0.4) * np.minimum(1, (b * 8 - y) / 0.4))
mus += pad
for i in range(1, len(M.L)): whoosh(st(i))
for ti in M.IMPACT: boom(ti)
boom(0.02, 0.5)
if name == "tierra":
    for k in np.arange(st(1) + 0.6, st(1) + 2.1, 0.07): tick(k)
    riser(st(5) - 1.4); ding(st(5) + 3.0); ding(st(5) + 4.6); pop(st(3) + 0.8); pop(st(6) + 0.3); whoosh(st(6) + 1.6, 0.3); pop(st(6) + 1.8)
elif name in ("elevador", "arenas", "everest"):
    riser(st(5) - 1.4)
    if name == "elevador":
        y_, e_ = E(0.5, 8); add(sfx, en(0) - 1.6, 0.6 * rs.randn(len(y_)) * e_)
        for k in range(6): pop(st(1) + 0.6 + k * 0.2, 0.15)
        pop(st(1) + 2.6); whoosh(st(2) + 0.3, 0.4)
        y_, e_ = E(0.6, 6); add(sfx, st(2) + 1.5, 0.5 * lp(rs.randn(len(y_)), 3) * e_)
        pop(st(2) + 3.0); pop(st(3) + 1.0)
        whoosh(st(4) + 0.4, 0.3)
        for k in np.arange(st(5) + 0.2, st(5) + 2.2, 0.03): tick(k, 0.05)
        ding(st(5) + 2.6); pop(st(5) + 4.0); whoosh(st(6) + 0.8, 0.3)
    elif name == "arenas":
        boom(en(0) - 1.6, 0.3); pop(st(1) + 0.4); pop(st(1) + 1.4); ding(st(1) + 2.8)
        pop(st(2) + 0.5); stamp_ = boom(st(3) + 1.6, 0.25); pop(st(4) + 0.3); pop(st(4) + 3.0)
        pop(st(5) + 0.4); ding(st(5) + 4.0); whoosh(st(6) + 0.8, 0.3)
    else:
        y_ = np.arange(int(Dt * sr)) / sr; add(sfx, 0, 0.06 * lp(rs.randn(len(y_)), 200) * 6 * (0.6 + 0.4 * np.sin(y_ * 0.7)))
        pop(st(1) + 0.4); pop(st(2) + 1.2); for_ = [tick(st(3) + k * 0.6, 0.2) for k in range(6)]
        pop(st(4) + 0.2); ding(st(5) + 0.8); whoosh(st(6) + 0.8, 0.3)
elif name in ("rayo", "avion", "jupiter"):
    riser(st(5) - 1.4)
    if name == "rayo":
        def thunder(at, v=0.6):
            y_, e_ = E(2.2, 1.8); add(sfx, at, v * lp(rs.randn(len(y_)), 120) * 6 * e_ + 0.5 * rs.randn(len(y_)) * np.exp(-y_ * 25))
        thunder(en(0) - 0.9, 0.9); thunder(st(1) + 0.2, 0.5); thunder(st(6), 0.3)
        for k in np.arange(st(1) + 0.6, st(1) + 2.4, 0.06): tick(k)
        for k in np.arange(st(2) + 0.3, st(2) + 1.9, 0.06): tick(k)
        pop(st(2) + 2.0); whoosh(st(3) + 0.8, 0.4); riser(st(4) + 0.6, 2.4, 0.1); pop(st(4) + 3.2)
        for k in range(10): pop(st(5) + 0.4 + k * 0.1, 0.12)
        ding(st(5) + 2.6); whoosh(st(6) + 1.6, 0.3)
    elif name == "avion":
        m_ = int((SC_ := (st(1), en(1)))[1] * sr) - int(SC_[0] * sr)
        y_ = np.arange(int((en(1) - (en(0) - 1.6)) * sr)) / sr; add(sfx, en(0) - 1.6, 0.35 * lp(rs.randn(len(y_)), 6) * np.exp(-y_ * 0.4))
        for k in range(4): pop(st(1) + 1.4 + k * 0.1)
        for k in np.arange(st(2), st(2) + 4.0, 0.25): tick(k, 0.2)
        pop(st(3) + 0.5); pop(st(3) + 2.6); whoosh(st(4), 0.4); pop(st(5) + 0.1); ding(st(5) + 1.8); whoosh(st(6) + 1.6, 0.3)
    else:
        whoosh(1.0, 0.25); pop(st(1) + 1.6)
        y_ = np.arange(int((en(2) - st(2)) * sr)) / sr; add(sfx, st(2), 0.3 * lp(rs.randn(len(y_)), 30) * 3)
        for k in np.arange(st(2) + 0.3, st(2) + 1.7, 0.06): tick(k)
        pop(st(2) + 3.4); riser(st(3), 3.0, 0.12)
        for k in np.arange(st(4) + 1.6, st(4) + 4.0, 0.1): tick(k)
        for k in np.arange(st(5) + 1.0, st(5) + 3.0, 0.06): tick(k)
        whoosh(st(6) + 1.6, 0.3)
elif name in ("cavar", "marianas", "sintraje"):
    riser(st(5) - 1.4)
    if name == "cavar":
        for k in np.arange(0.3, st(1), 0.33): tick(k, 0.2)
        for k in np.arange(st(2) + 0.3, st(2) + 3.3, 0.06): tick(k, 0.12)
        pop(st(2) + 1.0); for_ = [pop(st(3) + 0.3 + k * 0.09, 0.1) for k in range(19)]; pop(st(3) + 2.0)
        pop(st(4) + 0.3); pop(st(4) + 1.8); riser(st(4) + 1.8, 1.6, 0.15)
        for k in np.arange(st(5) + 2.4, st(5) + 3.6, 0.07): tick(k); 
        ding(st(5) + 3.6); whoosh(st(6) + 0.6, 0.3)
    elif name == "marianas":
        y_, e_ = E(1.2, 3); add(sfx, 3.0, 0.5 * lp(rs.randn(len(y_)), 20) * e_)
        riser(st(1), en(1) - st(1), 0.12); pop(st(1) + 1.2); boom(st(2) + 0.5, 0.25); pop(st(2) + 2.2)
        for k in np.arange(st(4) + 0.6, st(4) + 2.0, 0.07): tick(k)
        pop(st(4) + 3.2); riser(st(5) + 1.4, 1.6, 0.12); ding(st(5) + 3.0); whoosh(st(6) + 2.4, 0.3)
    else:
        whoosh(1.0, 0.3); boom(st(1) + 0.3, 0.3); pop(st(2) + 0.4)
        for k in np.arange(st(3), en(3), 0.12): pop(k, 0.05)
        pop(st(3) + 2.6)
        for k in np.arange(st(4), st(4) + 2.6, 0.17): tick(k, 0.2)
        for k in np.arange(st(5), en(5), 0.25): tick(k, 0.12)
        whoosh(st(6) + 1.4, 0.3)
elif name in ("sol", "humanos", "negro"):
    for i in range(1, 6): whoosh(st(i), 0.2); tick(st(i) + 0.1, 0.25); tick(st(i) + 0.25, 0.25)
    riser(st(5) - 1.4)
    if name == "sol":
        for k in np.arange(st(1), en(1), 0.25): tick(k, 0.12)
        pop(st(3) + 2.6); ding(st(4) + 0.2); ding(st(5) + 0.2); whoosh(st(6) + 1.6, 0.3)
    elif name == "humanos":
        for k in range(14): tick(1.0 + k * 0.15, 0.15)
        boom(st(2) + 0.6, 0.25); pop(st(2) + 3.0); boom(st(4) + 1.4, 0.25); pop(en(6) - 3.0); whoosh(en(6) - 3.2, 0.3)
    else:
        riser(st(2) + 0.3, 2.0, 0.15); riser(st(4), en(4) - st(4) - 1.8, 0.12); pop(st(3) + 0.6); pop(st(3) + 3.0); pop(st(5) + 1.6)
        for k in np.arange(st(5) + 2.6, st(5) + 5.6, 0.1): tick(k, 0.15)
        pop(st(6) + 0.3); pop(st(6) + 0.6); whoosh(st(6) + 2.0, 0.3)
elif name in ("animales", "historia", "espacio"):
    for k in range(5): pop(0.2 + k * 0.22)
    for i in range(1, 6): pop(st(i)); whoosh(st(i), 0.15)
    riser(st(5) - 1.2)
    if name == "animales":
        for k in range(30): pop(st(2) + 2.0 + k * 0.07, 0.08)
        pop(st(1) + 2.0); ding(st(3) + 2.2); pop(st(5) + 1.0); pop(st(5) + 2.2)
    elif name == "historia":
        ding(st(1) + 1.6); boom(st(2) + 1.0, 0.3); ding(st(2) + 2.2); pop(st(3) + 0.8); boom(st(4) + 1.4, 0.3)
        for tt in (2.4, 3.2, 4.0): pop(st(4) + tt)
        boom(st(5) + 2.0, 0.3)
    else:
        for k in range(4): pop(st(1) + 0.5 + k * 0.4, 0.15)
        for k in np.arange(st(1) + 1.6, st(1) + 3.2, 0.08): tick(k)
        for k in np.arange(st(2) + 1.0, st(2) + 2.6, 0.08): tick(k)
        for k in np.arange(st(3) + 1.0, st(3) + 2.8, 0.1): tick(k)
        ding(st(4) + 0.3)
        for k in range(30): pop(st(5) + 2.4 + k * 0.03, 0.05)
    for k in range(5): pop(st(6) + 0.2 + k * 0.15, 0.2)
    whoosh(st(6) + 2.4, 0.3)
elif name == "estratosfera":
    riser(0.3, en(0) - 1.1, 0.12); whoosh(en(0) - 0.8, 0.4)
    for k in np.arange(st(1) + 0.3, st(1) + 1.9, 0.07): tick(k)
    pop(st(1) + 2.4)
    for k in range(8): pop(st(2) + 0.3 + k * 0.25, 0.08)
    pop(st(2) + 0.5)
    riser(st(3) + 0.4, 2.6, 0.18)
    for k in np.arange(st(3) + 0.4, st(3) + 3.0, 0.06): tick(k)
    for k in np.arange(st(4), st(4) + 3.0, 0.2): whoosh(k + 0.2, 0.12)
    for k in np.arange(st(5), st(5) + 1.4, 0.07): tick(k)
    whoosh(st(5) + 1.4, 0.4); ding(st(5) + 3.0); pop(st(6) + 0.3); whoosh(st(6) + 1.8, 0.3)
elif name == "voyager":
    for k in np.arange(st(1) + 0.4, st(1) + 2.8, 0.08): tick(k)
    pop(st(1) + 3.0); riser(st(2) + 0.4, en(2) - st(2) - 1.2, 0.15)
    for k in np.arange(st(3) + 0.2, st(3) + 2.4, 0.06): tick(k)
    pop(st(4) + 0.6); whoosh(st(4) + 0.3, 0.2); whoosh(st(4) + 2.6, 0.2); pop(st(4) + 2.6); whoosh(st(5) + 2.2, 0.3); ding(st(5) + 2.4); pop(st(5) + 3.4); whoosh(st(6) + 0.4, 0.3)
elif name == "gta":
    pop(st(1) + 0.3); pop(st(1) + 1.4)
    for k in np.arange(st(1) + 2.2, st(1) + 3.6, 0.1): tick(k)
    pop(st(2) + 0.4); pop(st(2) + 1.8); pop(en(2) - 1.6); ding(en(2) - 1.0)
    for tt in (1.6, 2.6, 3.4): pop(st(3) + tt)
    ding(st(3) + 4.4); pop(st(4) + 0.3); pop(st(4) + 1.8); pop(st(4) + 2.6); pop(st(4) + 4.4)
    pop(st(5) + 0.3)
    for k in range(14): pop(st(5) + 0.4 + k * 0.12, 0.12)
    pop(st(6) + 0.3); pop(st(6) + 0.6); whoosh(st(6) + 2.0, 0.3)
elif name == "hera":
    riser(st(1), 2.6, 0.15)
    for k in np.arange(st(1) + 3.0, st(1) + 4.0, 0.07): tick(k)
    whoosh(st(2) + 0.5, 0.25); whoosh(st(2) + 2.6, 0.3); pop(st(2) + 2.6)
    for k in np.arange(st(3) + 2.4, st(3) + 3.4, 0.07): tick(k)
    whoosh(st(4) + 0.4, 0.3); pop(st(4) + 0.6); pop(st(4) + 3.0); whoosh(st(5) + 0.5, 0.2); pop(st(5) + 3.6); whoosh(st(6) + 0.4, 0.3)
elif name == "luna":
    riser(st(3) + 2.0, 1.4); pop(st(1) + 1.6); pop(st(2) + 0.6); pop(st(4) + 1.6); pop(st(4) + 3.6); ding(st(5) + 2.0); pop(en(5) - 1.6); whoosh(st(6) + 0.6, 0.3)
elif name == "cuerpo":
    for k in range(5): pop(0.4 + k * 0.25)
    for i in range(1, 6): pop(st(i))
    pop(st(1) + 1.4)
    for k in np.arange(st(2) + 2.4, st(2) + 4.0, 0.08): tick(k)
    for k in np.arange(0, en(3) - st(3), 0.86): boom(st(3) + k, 0.12)
    riser(st(4) + 1.2, 1.8); riser(st(5) + 1.8, 1.4); ding(st(5) + 3.2)
    for k in range(5): pop(st(6) + 0.2 + k * 0.15, 0.2)
    whoosh(st(6) + 2.4, 0.3)
elif name == "luz":
    for k in np.arange(0, st(1), 0.6): whoosh(k + 0.3, 0.12)
    for k in np.arange(st(1) + 0.4, st(1) + 1.8, 0.07): tick(k)
    riser(st(1) + 2.6, 2.0); whoosh(st(2) + 0.6, 0.3); ding(st(2) + 1.9); whoosh(st(3) + 0.4, 0.3)
    for k in np.arange(st(3) + 0.4, st(3) + 2.9, 0.1): tick(k)
    pop(st(3) + 3.4); riser(st(4) + 0.6, 3.0, 0.12); ding(en(4) - 0.8)
    for k in np.arange(st(5), en(5), 0.25): tick(k, 0.08)
    pop(st(6) + 0.3); whoosh(st(6) + 2.0, 0.3)
elif name == "datos":
    for k in range(5): pop(0.2 + k * 0.22)
    for i in range(1, 6): pop(st(i))
    for k in range(3): pop(st(1) + 1.2 + k * 0.3, 0.2)
    for k in np.arange(st(2) + 1.6, st(2) + 3.0, 0.07): tick(k)
    pop(st(3) + 0.5); pop(st(3) + 2.2); pop(st(4) + 0.3); pop(st(4) + 0.9); pop(st(4) + 2.3); riser(st(4) + 1.8, 1.4); ding(st(4) + 3.2)
    riser(st(5) - 1.2); pop(st(5) + 1.6); pop(st(5) + 3.6)
    for k in range(5): pop(st(6) + 0.2 + k * 0.15, 0.2)
    whoosh(st(6) + 2.4, 0.3)
else:
    riser(st(1), en(1) - st(1), 0.15)
    for k in np.arange(st(2) + 0.6, st(2) + 2.2, 0.07): tick(k)
    for k in np.arange(st(4) + 0.4, st(4) + 2.2, 0.09): tick(k)
    ding(st(4) + 2.2); pop(st(4) + 3.2); pop(st(1) + 1.6); pop(st(3) + 1.0); pop(st(5) + 0.6)
    pop(st(6) + 0.3); pop(st(6) + 1.3); whoosh(st(6) + 2.2, 0.3)
_sfx = os.path.join(M.ROOT, name, "sfx.py")
if os.path.exists(_sfx): exec(open(_sfx, encoding="utf-8").read(), globals())
for i in range(len(M.L)):
    a, r = sf.read(f"{M.ROOT}/{name}/l{i:02d}.wav")
    a = np.interp(np.arange(int(len(a) * sr / r)) * r / sr, np.arange(len(a)), a); add(vox, M.L[i][0], a)
vox /= np.max(np.abs(vox))
ev = np.convolve((np.abs(vox) > 0.02).astype(float), np.ones(int(0.25 * sr)) / int(0.25 * sr), 'same')
mus = mus / np.max(np.abs(mus)) * 0.3 * (1 - 0.5 * np.clip(ev * 3, 0, 1))
out = mus + 0.5 * sfx / np.max(np.abs(sfx)) + 1.0 * vox
out *= np.minimum(1, (Dt - t) / 0.08); out = np.tanh(out * 1.1); out = out / np.max(np.abs(out)) * 0.95
w = wave.open(f"{M.ROOT}/{name}/audio.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype("<i2").tobytes()); w.close(); print(name, Dt)
