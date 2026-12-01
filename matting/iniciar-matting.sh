#!/usr/bin/env bash
# Inicia o Studio Flow Matting. Passe opções extras se quiser, ex.: --modelo maximo
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ ! -x "$AQUI/.venv/bin/python" ]; then
  echo "Rode primeiro: bash $AQUI/instalar-matting-linux.sh"; read -r -p "Enter para sair"; exit 1
fi
"$AQUI/.venv/bin/python" "$AQUI/studio_flow_matting.py" "$@"
