# Uso: python3 tools/voice.py <nombre>  -> genera lNN.wav y durs.json desde proyectos/<nombre>/script.json
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
name = sys.argv[1]; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proyectos", name)
H = os.path.expanduser("~/kokoro")
k = Kokoro(f"{H}/kokoro-v1.0.onnx", f"{H}/voices-v1.0.bin")
S = json.load(open(os.path.join(root, "script.json"), encoding="utf-8")); D = []
for i, (v, _) in enumerate(S):
    a, sr = k.create(v, voice="em_alex", speed=1.12, lang="es")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 200):idx[-1] + 400]
    sf.write(os.path.join(root, f"l{i:02d}.wav"), a, sr); D.append(round(len(a) / sr, 3))
json.dump(D, open(os.path.join(root, "durs.json"), "w"))
print("duraciones", D, "total aprox", round(sum(D) + 0.22 * (len(D) - 1), 1), "s")
