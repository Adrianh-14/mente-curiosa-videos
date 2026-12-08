# Uso: python3 tools/voice.py <nombre> [voz]   -> proyectos/<nombre>/lNN.wav + durs.json (voz por defecto: ef_dora)
import json, numpy as np, soundfile as sf, os, sys
from kokoro_onnx import Kokoro
CF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = sys.argv[1]; voice = sys.argv[2] if len(sys.argv) > 2 else "ef_dora"
os.chdir(os.path.join(CF, "proyectos", name))
H = os.path.expanduser("~/kokoro"); k = Kokoro(f"{H}/kokoro-v1.0.onnx", f"{H}/voices-v1.0.bin")
S = json.load(open("script.json")); D = []
for i, v in enumerate(S):
    a, sr = k.create(v, voice=voice, speed=1.1, lang="es")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 200):idx[-1] + 400]
    sf.write(f"l{i:02d}.wav", a, sr); D.append(round(len(a) / sr, 3))
json.dump(D, open("durs.json", "w")); print("duraciones", D, "total aprox", round(sum(D) + 0.3 * len(D) + 2.1, 1), "s")
