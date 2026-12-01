#!/usr/bin/env bash
# Abre o "estúdio" completo: Studio Flow Matting (fundo com IA) + OBS na placa NVIDIA.
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -x "$AQUI/matting/.venv/bin/python" ] && ! pgrep -f studio_flow_matting.py >/dev/null; then
  "$AQUI/matting/.venv/bin/python" "$AQUI/matting/studio_flow_matting.py" >/tmp/studio-flow-matting.log 2>&1 &
  sleep 4   # dá tempo da câmera virtual começar antes do OBS abrir
fi
if command -v nvidia-smi >/dev/null 2>&1; then
  export __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia
fi
if command -v obs >/dev/null 2>&1; then exec obs "$@"; else exec flatpak run com.obsproject.Studio "$@"; fi
