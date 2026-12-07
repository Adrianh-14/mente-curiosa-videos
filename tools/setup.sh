#!/bin/bash
# Instala la voz Kokoro (em_alex) y dependencias. Idempotente.
set -e
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow 2>/dev/null
mkdir -p "$HOME/kokoro"; cd "$HOME/kokoro"
[ -s kokoro-v1.0.onnx ] || curl -sSL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices-v1.0.bin ] || curl -sSL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
which ffmpeg >/dev/null || pip install --break-system-packages -q imageio-ffmpeg
echo "setup ok"
