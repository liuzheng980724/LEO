#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
home="${COMFY_HOME:-$HOME/ComfyUI-Installs/ComfyUI}"
mkdir -p .runtime/user .runtime/input .runtime/out
mkdir -p .runtime/user/default/workflows
cp Tan-fitted.glb .runtime/out/Tan-fitted.glb
cp backgrounds/LEO-classroom*.png .runtime/input/
cp -n LEO.json .runtime/user/default/workflows/LEO-Tan.json || true
if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  OLLAMA_HOST=127.0.0.1:11434 ollama serve >.runtime/ollama.log 2>&1 &
  pid=$!
  trap 'kill "$pid" 2>/dev/null || true' EXIT
fi
echo 'LEO  http://127.0.0.1:8199/leo'
"$home/ComfyUI/.venv/bin/python3" "$home/ComfyUI/main.py" --database-url "sqlite:///$PWD/.runtime/leo.db" --cpu --listen 127.0.0.1 --port 8199 --base-directory "$PWD" --user-directory "$PWD/.runtime/user" --input-directory "$PWD/.runtime/input" --output-directory "$PWD/.runtime/out" --temp-directory "$PWD/.runtime/temp" --models-directory "$HOME/ComfyUI-Shared/models" --disable-auto-launch
