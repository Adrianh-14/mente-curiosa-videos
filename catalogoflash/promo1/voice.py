import json, numpy as np, soundfile as sf, os, sys
from kokoro_onnx import Kokoro
H = os.path.expanduser("~/kokoro"); k = Kokoro(f"{H}/kokoro-v1.0.onnx", f"{H}/voices-v1.0.bin")
voice = sys.argv[1] if len(sys.argv) > 1 else "ef_dora"
S = json.load(open("script.json")); D = []
for i, v in enumerate(S):
    a, sr = k.create(v, voice=voice, speed=1.1, lang="es")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 200):idx[-1] + 400]
    sf.write(f"l{i:02d}.wav", a, sr); D.append(round(len(a) / sr, 3))
json.dump(D, open("durs.json", "w")); print(D, sum(D))
