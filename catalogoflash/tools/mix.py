# Uso: python3 tools/mix.py <nombre>  -> proyectos/<nombre>/audio.wav  (sonidos extra opcionales en proyectos/<nombre>/sfx.py)
import json, numpy as np, soundfile as sf, os, sys
CF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(CF, "proyectos", sys.argv[1]))
D = json.load(open("durs.json")); GAP, T0 = 0.3, 0.3
S = []; t = T0
for d in D: S.append((t, t + d)); t += d + GAP
TOT = S[-1][1] + 1.8; sr = 24000; n = int(TOT * sr)
vox = np.zeros(n); mus = np.zeros(n); sfx = np.zeros(n); rs = np.random.RandomState(3)
def add(buf, at, sig):
    i = int(at * sr); m = min(len(sig), n - i)
    if 0 <= i < n: buf[i:i + m] += sig[:m]
for i, (a, b) in enumerate(S):
    w, r = sf.read(f"l{i:02d}.wav"); assert r == sr; add(vox, a, w)
def E(d, k): y = np.arange(int(d * sr)) / sr; return y, np.exp(-y * k)
def pop(at, v=.25): y, e = E(.1, 35); add(sfx, at, v * np.sin(2 * np.pi * (700 + 900 * y / .1) * y) * e)
def ding(at, v=.2):
    for f, vv in ((1320, v), (1980, v / 2)): y, e = E(.7, 5); add(sfx, at, vv * np.sin(2 * np.pi * f * y) * e)
def whoosh(at, v=.18):
    y = np.arange(int(.45 * sr)) / sr; add(sfx, at - .2, v * np.convolve(rs.randn(len(y)), np.ones(10) / 10, 'same') * np.sin(np.pi * y / .45) ** 2)
# música alegre 112 bpm, tonalidad mayor
b = 60 / 112; prog = [261.6, 196.0, 220.0, 174.6]
for k, bt in enumerate(np.arange(0, TOT, b / 2)):
    root = prog[(k // 16) % 4]
    if k % 4 == 0 or k % 8 == 3: y, e = E(.35, 8); add(mus, bt, .45 * np.sin(2 * np.pi * (root / 4 + 50 * np.exp(-y * 30)) * y) * e)
    if k % 4 == 2: y, e = E(.15, 22); add(mus, bt, .18 * rs.randn(len(y)) * e)
    y, e = E(.04, 100); add(mus, bt, .04 * rs.randn(len(y)) * e)
    ch = [1, 1.26, 1.5, 2][(k) % 4]; y, e = E(.25, 10)
    add(mus, bt, .05 * np.sin(2 * np.pi * root * ch * y) * e)
for i in range(1, len(S)): whoosh(S[i][0] - .15)
if os.path.exists("sfx.py"): exec(open("sfx.py").read())  # usa pop/ding/whoosh(at) y S[i][0]
env = np.ones(n); fade = int(1.2 * sr); env[-fade:] = np.linspace(1, 0, fade)
mix = vox * 1.0 + mus * 0.35 + sfx * 0.8
mix = mix * env; mix = mix / max(1e-6, np.abs(mix).max()) * 0.92
sf.write("audio.wav", mix, sr); print(TOT)
