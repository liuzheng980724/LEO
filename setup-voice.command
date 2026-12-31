#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
mkdir -p .runtime/voice
cd .runtime/voice
if [[ ! -x env/bin/python ]]; then
  uv venv --python "${COMFY_HOME:-$HOME/ComfyUI-Installs/ComfyUI}/standalone-env/bin/python3" env
fi
uv pip install --python env/bin/python sherpa-onnx==2.0.4 numpy==2.6.0
model=kokoro-multi-lang-v1_1
if [[ ! -s "$model/voices.bin" || ! -s "$model/model.onnx" ]]; then
  curl -fLsS --retry 2 "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$model.tar.bz2" -o kokoro.tar.bz2
  tar -xjf kokoro.tar.bz2
fi
