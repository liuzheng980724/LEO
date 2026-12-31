#!/bin/zsh
set -eu
cd "${0:A:h}"
home="${COMFY_HOME:-$HOME/ComfyUI-Installs/ComfyUI}/ComfyUI"
r="$PWD/.runtime/studio"
mkdir -p "$r/user/default/workflows" "$r/input" "$r/out"
cp Tan-transparent.png "$r/input/"
for graph in Tan-Fit.json Tan-Hunyuan.json Classroom*.json; do cp -n "$graph" "$r/user/default/workflows/" || true; done
export PYTORCH_ENABLE_MPS_FALLBACK=1
"$home/.venv/bin/python3" "$home/main.py" --database-url "sqlite:///$r/leo.db" --listen 127.0.0.1 --port 8200 --base-directory "$PWD" --user-directory "$r/user" --input-directory "$r/input" --output-directory "$r/out" --temp-directory "$r/temp" --models-directory "$PWD/.runtime/models" --disable-auto-launch "$@"
